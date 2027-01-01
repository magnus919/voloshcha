#!/usr/bin/env bash
# Run locally on the maintainer's machine; deploy a tested immutable release.
set -euo pipefail
cd "$(dirname "$0")/.."
test -z "$(git status --porcelain -- data/sql)"
python3 restore.py --force
python3 build.py
node tests/test.mjs
python3 tests/test_static_compression.py
rev="$(git rev-parse --short=12 HEAD)"
host="${DEPLOY_HOST:-saru}"
remote="${DEPLOY_DIR:-docker-compose/voloshcha}"
ssh "$host" "mkdir -p ~/$remote/web/releases/$rev"
COPYFILE_DISABLE=1 tar --no-xattrs -C dist -cf - . | ssh "$host" "tar -xf - -C ~/$remote/web/releases/$rev"
ssh "$host" "cd ~/$remote/web && test -s releases/$rev/index.html && test -s releases/$rev/data.json && ln -sfn releases/$rev current.next && mv -Tf current.next current"
# Retain ten recent reproducible static builds plus the active target.
# Bounded cleanup is only performed after the current symlink has switched.
ssh "$host" "python3 - --web-root ~/$remote/web --keep 10 --limit 40 --apply" < deploy/prune_releases.py
