#!/bin/bash
set -euo pipefail
umask 077

app=apps/kdg-capture
base=.local/kdg-questionnaire-story12-20261126
mkdir -p "$base"
proof=$(realpath "$(mktemp -d -p "$base" qualification.XXXXXX)")
printf '%s\n' "$proof"
binding="$proof/binding"
mkdir -m 755 "$binding"
python3 -I -B - "$app" "$binding" <<'PY' > "$proof/source.sha256"
import hashlib
from pathlib import Path
import sys
app, binding = map(Path, sys.argv[1:])
sys.path.insert(0, str(app / 'deployment'))
from verify_runtime import SOURCES
inputs = {name: name for name in (*SOURCES, 'alembic.ini', 'migrations/env.py', 'migrations/policy.py',
    'migrations/versions/0001_foundation.py',
    'migrations/candidates/initial_questionnaire/0004_questionnaire_setup.py',
    'database-tools/owned_migration.py', 'deployment/questionnaire_setup.py',
    'migrations/tests/qualify_questionnaire_setup.py', 'migrations/tests/qualify_questionnaire_setup.sh')}
for name in ('0002_capture_storage.py', '0003_provision_eligibility.py'):
    inputs[f'migrations/candidates/{name}'] = f'migrations/predecessors/{name}'
for source, target in sorted(inputs.items()):
    path = binding / 'app' / target
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (app / source).read_bytes()
    path.write_bytes(data)
    path.chmod(0o644)
    print(f'{hashlib.sha256(data).hexdigest()}  {app / source}')
for directory in binding.rglob('*'):
    if directory.is_dir():
        directory.chmod(0o755)
PY

previous=$(realpath .local/kdg-api-tls/proof.final.UNLMyp/context/runtime-bundle)
current_context=${KDG_QUESTIONNAIRE_PROOF_CURRENT_CONTEXT:-.local/kdg-questionnaire-story12-20261126/package-9fVvoaoE/context}
python=$(realpath "$current_context/runtime-bundle/python")
sites=$(realpath services/access/.venv/lib/python3.15/site-packages)
python3 -I -B - "$previous" "$app" <<'PY' > "$proof/predecessor-owner.txt"
import hashlib
import json
from pathlib import Path
import sys
bundle = Path(sys.argv[1])
sys.path.insert(0, str(Path(sys.argv[2]) / 'deployment'))
from verify_runtime import inventory
provenance = (bundle / 'provenance.json').read_bytes()
digest = hashlib.sha256(provenance).hexdigest()
assert digest == 'f3657ddafa28afb42f75b88e6d5902454576c83e5b2de15dc972e227ed669822'
print(digest, 'provenance.json')
manifest = json.loads(provenance)
assert inventory(bundle, expected=manifest['files']) == manifest['files']
for name, digest in manifest['inputs'].items():
    path = bundle / 'owner-code' / name
    if path.is_file():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        print(digest, name)
PY

database_image='public.ecr.aws/supabase/postgres@sha256:e85bc10ac5b141223b289e1e8dc8d448cf3df92501917149db0366b9c5aaf053'
expected='sha256:c4be96218454e68421a29c712e1a83c7a9fe186208c725d8bb2ebb474e2042f2'
carrier='python:3.12-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e'
test "$(docker image inspect --format '{{.Id}}' "$database_image")" = "$expected"
docker image inspect --format '{{.Id}}' "$carrier" > "$proof/carrier-image-id"
nonce=$(basename "$proof")
name="kdg-questionnaire-${nonce#qualification.}"
container=$(docker run -d --pull=never --name "$name" --label "agriplatform.kdg-questionnaire=$nonce" \
    --network none --read-only --cap-drop ALL --security-opt no-new-privileges:true \
    --pids-limit 128 --memory 384m --cpus 1 --tmpfs /tmp:rw,nosuid,nodev,size=192m,mode=1777 \
    --user postgres --entrypoint /bin/bash "$database_image" -c '
        set -eu
        export HOME=/tmp LC_ALL=C
        printf "%s\n" "synthetic-kdg-bootstrap" > /tmp/bootstrap-password
        initdb -D /tmp/pg -U postgres --auth-local=trust --auth-host=scram-sha-256 --no-locale --encoding=UTF8 --pwfile=/tmp/bootstrap-password
        rm -- /tmp/bootstrap-password
        exec postgres -D /tmp/pg -c listen_addresses=127.0.0.1 -p 55431 -c unix_socket_directories=/tmp -c max_connections=16
    ')
printf '%s\n' "$container" > "$proof/container-id"
format='{"image":{{json .Image}},"network":{{json .HostConfig.NetworkMode}},"read_only":{{json .HostConfig.ReadonlyRootfs}},"running":{{json .State.Running}},"exit_code":{{json .State.ExitCode}},"oom_killed":{{json .State.OOMKilled}},"mounts":{{json .Mounts}}}'
worker=''
verified=false
cleanup() {
    result=$?
    trap - EXIT
    set +e
    if [[ -n "$worker" ]]; then
        docker stop --time 3 "$worker" > /dev/null
        docker inspect --format "$format" "$worker" > "$proof/worker-terminal.json"
    fi
    docker stop --signal SIGINT --time 12 "$container" > /dev/null
    docker inspect --format "$format" "$container" > "$proof/terminal.json"
    if [[ "$verified" == true ]]; then
        if python3 -I -B -c 'import json,sys; assert all(not x["running"] and x["exit_code"] == 0 and not x["oom_killed"] and all(m["Type"] != "volume" for m in x["mounts"]) for x in [json.load(open(path)) for path in sys.argv[1:]])' "$proof/terminal.json" "$proof/worker-terminal.json"; then
            docker rm "$worker" "$container" > /dev/null && printf '%s\n' 'containers_removed_no_named_volumes' > "$proof/cleanup.txt"
        fi
        [[ -f "$proof/cleanup.txt" ]] || result=1
    fi
    exit "$result"
}
trap cleanup EXIT

docker inspect --format "$format" "$container" > "$proof/running.json"
python3 -I -B -c 'import json,sys; d=json.load(open(sys.argv[1])); assert d["image"] == sys.argv[2] and d["network"] == "none" and d["read_only"] and d["running"] and all(m["Type"] != "volume" for m in d["mounts"])' "$proof/running.json" "$expected"
for (( attempt=0; attempt<25; attempt++ )); do
    if docker exec "$container" pg_isready -q -t 1 -h 127.0.0.1 -p 55431 -U postgres; then break; fi
    sleep 0.5
done
[[ "$attempt" -lt 25 ]]
worker=$(docker create --pull=never --name "$name-worker" --label "agriplatform.kdg-questionnaire=$nonce" \
    --network "container:$container" --read-only --cap-drop ALL --security-opt no-new-privileges:true \
    --pids-limit 64 --memory 256m --cpus 1 --user 65532:65532 --tmpfs /tmp:rw,nosuid,nodev,size=8m,mode=1777 \
    --mount "type=bind,src=$binding,dst=/proof,readonly" \
    --mount "type=bind,src=$previous/owner-code,dst=/previous,readonly" \
    --mount "type=bind,src=$previous/python,dst=/opt/previous-python,readonly" \
    --mount "type=bind,src=$previous/site-packages,dst=/opt/previous-site-packages,readonly" \
    --mount "type=bind,src=$python,dst=/opt/python,readonly" \
    --mount "type=bind,src=$sites,dst=/opt/site-packages,readonly" \
    -e PYTHONNOUSERSITE=1 -e PYTHONPATH=/opt/site-packages --entrypoint /opt/python/bin/python3.15 "$carrier" \
    -B -P /proof/app/migrations/tests/qualify_questionnaire_setup.py)
printf '%s\n' "$worker" > "$proof/worker-id"
timeout 75s docker start -a "$worker" > "$proof/result.json" 2> "$proof/runner.log"
python3 -I -B -c 'import json,sys; assert json.load(open(sys.argv[1]))["passed"] is True' "$proof/result.json"
sha256sum --check "$proof/source.sha256" > "$proof/source-verification.log"
verified=true
