"""Drain one exact gateway under the cutover's existing locked recovery journal."""
import json
from pathlib import Path
import re
import subprocess
from time import monotonic, sleep

import gateway_drain_network as network
from stage_upstreams import DOCKER


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def system(args, deadline, *, value=None):
    remaining = deadline - monotonic()
    require(remaining > 0, 'kdg_gateway_drain_deadline')
    if value is None:
        input_option = {'stdin': subprocess.DEVNULL}
    else:
        input_option = {'input': value}
    result = subprocess.run(args, **input_option, capture_output=True, timeout=min(12, remaining))
    require(result.returncode == 0, 'kdg_gateway_drain_command_failed')
    return result.stdout


class DrainFence:
    def __init__(self, request, marker, persist):
        self.runtime = network.IngressFence(request['operation'], request['drain_addresses'], system)
        self.bindings = request['drain_addresses']
        self.marker = marker
        self.persist = persist

    def write(self, state, handles=None):
        self.marker['fence'] = {'state': state, 'handles': handles}
        self.persist()

    def status(self):
        row = self.marker['fence']
        require(row.keys() == {'state', 'handles'} and row['state'] in ('open', 'installing', 'closed', 'opening'),
                'kdg_gateway_fence_custody_changed')
        state, handles = row['state'], row['handles']
        require((handles is None and state != 'closed') or (state in ('closed', 'opening')
                and isinstance(handles, list) and len(handles) == len(self.bindings) + 2
                and all(type(item) is int and item > 0 for item in handles)), 'kdg_gateway_fence_custody_changed')
        return state, handles

    def close(self, deadline):
        state, saved = self.status()
        actual = self.runtime.identity(deadline)
        if actual is not None:
            require(state == 'installing' or (state in ('closed', 'opening') and actual == saved),
                    'kdg_gateway_fence_custody_changed')
            network.selected_addresses(system, self.bindings, deadline)
        else:
            require(state != 'closed', 'kdg_gateway_fence_custody_changed')
            self.write('installing')
            actual = self.runtime.install(deadline)
        self.write('closed', actual)

    def require_closed(self, deadline):
        state, saved = self.status()
        require(state == 'closed' and self.runtime.identity(deadline) == saved,
                'kdg_gateway_fence_custody_changed')
        network.selected_addresses(system, self.bindings, deadline)

    def open(self, deadline):
        state, saved = self.status()
        actual = self.runtime.identity(deadline)
        permitted = (state == 'installing' or state == 'open' and actual is None
                     or state == 'closed' and actual == saved
                     or state == 'opening' and (actual is None or actual == saved))
        require(permitted, 'kdg_gateway_fence_custody_changed')
        network.selected_addresses(system, self.bindings, deadline)
        if state == 'open':
            return
        self.write('opening', actual)
        if actual is not None:
            self.runtime.remove(actual, deadline)
        require(self.runtime.identity(deadline) is None, 'kdg_gateway_fence_custody_changed')
        self.write('open')


def container_runtime(gateway, deadline):
    document = system((*DOCKER, 'container', 'inspect', '--format',
                       '[{{json .Id}},{{json .State}},{{json .Config.StopSignal}},'
                       '{{json .NetworkSettings.SandboxKey}},{{json .NetworkSettings.Ports}}]',
                       gateway['Id']), deadline)
    identifier, state, signal, sandbox, ports = json.loads(document)
    require(identifier == gateway['Id'] and state['StartedAt'] == gateway['State.StartedAt']
            and signal in ('SIGQUIT', 'QUIT'), 'kdg_gateway_drain_lifetime_changed')
    if state['Running']:
        published = {name: value for name, value in ports.items() if value}
        require(published.keys() == {'9443/tcp'} and
                sorted((item['HostIp'], item['HostPort']) for item in published['9443/tcp']) ==
                [('0.0.0.0', '443'), ('::', '443')],
                'kdg_gateway_drain_listener_changed')
    return state, sandbox


def gateway_listener_census(gateway, deadline):
    state, sandbox = container_runtime(gateway, deadline)
    require(state['Running'] and not state['OOMKilled'] and type(state['Pid']) is int and state['Pid'] > 0
            and isinstance(sandbox, str) and re.fullmatch(r'/var/run/docker/netns/[a-f0-9]{12}', sandbox),
            'kdg_gateway_drain_runtime_invalid')
    sockets = network.namespace_census(state['Pid'], Path(sandbox), network.GATEWAY_PORT)
    require(sockets['listener_families'] == [4, 6], 'kdg_gateway_drain_listener_changed')
    require(container_runtime(gateway, deadline) == (state, sandbox), 'kdg_gateway_drain_lifetime_changed')
    return sockets['active']


def accepted_work_empty(gateway, fence, deadline):
    fence.require_closed(deadline)
    active = gateway_listener_census(gateway, deadline) + network.host_census(network.HOST_PORT)['active']
    fence.require_closed(deadline)
    return active == 0


def graceful_stop(gateway, fence, deadline):
    fence.require_closed(deadline)
    state, _ = container_runtime(gateway, deadline)
    require(state['Running'] and not state['OOMKilled'], 'kdg_gateway_drain_runtime_invalid')
    # A bounded Docker stop escalates to SIGKILL. Send only the graceful signal.
    system((*DOCKER, 'container', 'kill', '--signal', 'SIGQUIT', gateway['Id']), deadline)
    while monotonic() < deadline:
        state, _ = container_runtime(gateway, deadline)
        if not state['Running']:
            require(state['ExitCode'] == 0 and not state['OOMKilled'] and not state['Dead'],
                    'kdg_gateway_graceful_stop_unverified')
            return
        sleep(min(0.25, max(0, deadline - monotonic())))
    raise ValueError('kdg_gateway_graceful_stop_unverified')
