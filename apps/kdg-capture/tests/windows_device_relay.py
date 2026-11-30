"""Unprivileged TLS byte relay for one temporary private KDG device target."""
import argparse
import asyncio
from ipaddress import ip_address, ip_network
import signal
import sys
import threading


def private_ipv4(value):
    address = ip_address(value)
    if not any(address in ip_network(network) for network in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')):
        raise argparse.ArgumentTypeError('private_ipv4_required')
    return address


async def copy(source, destination):
    while data := await source.read(65536):
        destination.write(data)
        await destination.drain()
    if destination.can_write_eof():
        destination.write_eof()


async def run(bind, upstream, peers, seconds):
    connections = set()
    stopped = asyncio.Event()
    loop = asyncio.get_running_loop()

    def parent_pipe():
        sys.stdin.buffer.read(1)
        if not loop.is_closed():
            loop.call_soon_threadsafe(stopped.set)

    async def relay(reader, writer):
        current = asyncio.current_task()
        address = writer.get_extra_info('peername')
        if not address or ip_address(address[0]) not in peers or len(connections) >= 24:
            writer.close()
            return
        connections.add(current)
        backend = None
        try:
            async with asyncio.timeout(25):
                backend_reader, backend = await asyncio.open_connection(str(upstream), 8443)
                async with asyncio.TaskGroup() as transfer:
                    transfer.create_task(copy(reader, backend))
                    transfer.create_task(copy(backend_reader, writer))
        except (OSError, TimeoutError, ExceptionGroup):
            pass
        finally:
            writer.close()
            if backend:
                backend.close()
            connections.discard(current)

    if hasattr(signal, 'SIGBREAK'):
        signal.signal(signal.SIGBREAK, lambda *_: loop.call_soon_threadsafe(stopped.set))
    with_timeout = asyncio.create_task(asyncio.sleep(seconds))
    parent = asyncio.create_task(stopped.wait())
    try:
        async with await asyncio.start_server(relay, str(bind), 8443, backlog=24):
            threading.Thread(target=parent_pipe, daemon=True).start()
            print('kdg_device_relay_ready', flush=True)
            await asyncio.wait((with_timeout, parent), return_when=asyncio.FIRST_COMPLETED)
    finally:
        for task in (*connections, parent, with_timeout):
            task.cancel()
        await asyncio.gather(*connections, parent, with_timeout, return_exceptions=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--bind', required=True, type=private_ipv4)
    parser.add_argument('--upstream', required=True, type=private_ipv4)
    parser.add_argument('--peers', required=True, type=ip_network)
    parser.add_argument('--seconds', required=True, type=int, choices=range(1, 3601), metavar='1..3600')
    args = parser.parse_args()
    if args.bind not in args.peers or args.peers.prefixlen < 24 or args.upstream in args.peers:
        parser.error('exact private LAN range required')
    asyncio.run(run(args.bind, args.upstream, args.peers, args.seconds))
