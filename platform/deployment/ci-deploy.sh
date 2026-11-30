#!/usr/bin/env bash
set +x
set -euo pipefail
if [[ -z "${REGISTRY_ACTOR:-}" || -z "${REGISTRY_TOKEN:-}" ]]; then
  echo "Missing temporary registry inputs" >&2; exit 1
fi
actor_pattern='^[A-Za-z0-9][A-Za-z0-9_-]{0,100}(\[bot\])?$'
# GitHub stateless installation tokens contain JWT dots and base64url hyphens.
if ! [[ "$REGISTRY_ACTOR" =~ $actor_pattern && "$REGISTRY_TOKEN" =~ ^[A-Za-z0-9_.-]{1,4096}$ ]]; then
  echo "Invalid registry credentials" >&2; exit 1
fi
if ! [[ "${GITHUB_RUN_ID:-}" =~ ^[0-9]+$ && "${GITHUB_RUN_ATTEMPT:-}" =~ ^[0-9]+$ ]]; then
  echo "Invalid GitHub run identifiers" >&2; exit 1
fi
RELEASE_PROFILE=${RELEASE_PROFILE:-default}
[[ "$RELEASE_PROFILE" == default || "$RELEASE_PROFILE" == leave-pilot || "$RELEASE_PROFILE" == hosted-retaining ]]
: "${DEPLOY_ENV:?}" "${RELEASE_SHA:?}" "${DEPLOY_HOST:?}" "${DEPLOY_USER:?}" "${SSH_PRIVATE_KEY:?}" "${SSH_KNOWN_HOSTS:?}"
[[ "$DEPLOY_ENV" == staging || "$DEPLOY_ENV" == production ]]
[[ "$RELEASE_SHA" =~ ^[0-9a-f]{40}$ ]]
[[ "$DEPLOY_HOST" =~ ^[a-zA-Z0-9.-]+$ && "$DEPLOY_USER" =~ ^[a-z_][a-z0-9_-]*$ ]]
if [[ "$DEPLOY_ENV" == production ]]; then
  [[ "$RELEASE_PROFILE" == hosted-retaining ]]
  python3 platform/deployment/wireguard/runner.py validate
else
  [[ "$RELEASE_PROFILE" != hosted-retaining ]]
fi
ssh_directory=$(mktemp -d)
trap 'rm -f "$ssh_directory/deploy_key" "$ssh_directory/known_hosts" "$ssh_directory/release-source.tar"; rmdir "$ssh_directory"' EXIT
printf '%s\n' "$SSH_PRIVATE_KEY" > "$ssh_directory/deploy_key"
chmod 600 "$ssh_directory/deploy_key"
printf '%s\n' "$SSH_KNOWN_HOSTS" > "$ssh_directory/known_hosts"
chmod 600 "$ssh_directory/known_hosts"
remote="${DEPLOY_USER}@${DEPLOY_HOST}"
options=(-i "$ssh_directory/deploy_key" -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=yes -o GlobalKnownHostsFile=/dev/null -o "UserKnownHostsFile=$ssh_directory/known_hosts" -o ConnectTimeout=10 -o ConnectionAttempts=2 -o ServerAliveInterval=15 -o ServerAliveCountMax=3)
if [[ "$DEPLOY_ENV" == production ]]; then
  python3 - <<'PYREQUEST' | ssh "${options[@]}" "$remote" retaining-release
import json
import os
import sys
from pathlib import Path

release = json.loads(Path('images.json').read_text())
if release.get('sha') != os.environ['RELEASE_SHA']:
    raise SystemExit('Production image identity differs from selected source')
json.dump({'schema_version': 1, 'action': 'deploy', 'release': release,
           'public_target': {'site': os.environ['PUBLIC_SITE_ORIGIN'], 'api': os.environ['PUBLIC_API_ORIGIN'],
                             'supabase_url': os.environ['VITE_SUPABASE_URL'],
                             'pts_file_origin': os.environ['PUBLIC_PTS_FILE_ORIGIN']},
           'registry': {'actor': os.environ['REGISTRY_ACTOR'], 'token': os.environ['REGISTRY_TOKEN']}},
          sys.stdout)
PYREQUEST
  exit
fi
python3 - <<'PYCONFIG'
import json,os
from pathlib import Path
config={key:os.environ[field] for key,field in [('environment','DEPLOY_ENV'),('site','PUBLIC_SITE_ORIGIN'),('api','PUBLIC_API_ORIGIN'),('supabase_url','VITE_SUPABASE_URL'),('pts_file_origin','PUBLIC_PTS_FILE_ORIGIN')]}
if os.environ.get('RELEASE_PROFILE')=='leave-pilot':config.update(release_profile='leave-pilot',leave_site='https://leave.machon.io')
Path('public-config.json').write_text(json.dumps(config))
PYCONFIG
# Tracked source only, no local environment, archives or ignored libraries.
git archive --format=tar "$RELEASE_SHA" > "$ssh_directory/release-source.tar"
ssh "${options[@]}" "$remote" true
ssh "${options[@]}" "$remote" "mkdir -p /srv/agriplatform/incoming/$RELEASE_SHA"
scp "${options[@]}" "$ssh_directory/release-source.tar" images.json public-config.json "$remote:/srv/agriplatform/incoming/$RELEASE_SHA/"
# Target account needs root access; temporary GHCR credentials travel only through strict SSH stdin.
printf '%s\n%s\n' "$REGISTRY_ACTOR" "$REGISTRY_TOKEN" | ssh "${options[@]}" "$remote" "tar -xf /srv/agriplatform/incoming/$RELEASE_SHA/release-source.tar -C /srv/agriplatform/incoming/$RELEASE_SHA && python3 /srv/agriplatform/incoming/$RELEASE_SHA/platform/deployment/registry-deploy.py --profile $RELEASE_PROFILE --public-config /srv/agriplatform/incoming/$RELEASE_SHA/public-config.json --environment $DEPLOY_ENV --sha $RELEASE_SHA --images /srv/agriplatform/incoming/$RELEASE_SHA/images.json --config /etc/agriplatform/$DEPLOY_ENV.json --release-dir /srv/agriplatform/releases/$RELEASE_SHA-${GITHUB_RUN_ID:?}-${GITHUB_RUN_ATTEMPT:?}"
