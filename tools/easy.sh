#!/usr/bin/env bash
# Run in Google Cloud Shell from a clone of Chanksyou/NYCDEP.
set -euo pipefail
cd "$(dirname "$0")/.."
release=efc3ddcd5f6e7ff136efd982c78ba193a230c94c
number=794838783182
region=us-east1
api=myblock-dep-api
web=myblock-dep-web
public=https://myblock-dep.cloud.run
[[ $(git ls-remote origin refs/heads/main | cut -f1) == "$release" ]] || {
  echo 'Main changed. Review the new version before deploying.' >&2
  exit 1
}
project=$(gcloud projects describe "$number" --format='value(projectId)')
[[ -n "$project" ]]
run() { gcloud run "$@" --project="$project" --region="$region" --quiet; }
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
declare -A old new
active() {
  run services describe "$1" --format=json | jq -er '
    [.status.traffic[] | select(.percent == 100)] | if length == 1 then .[0].revisionName else error("Unexpected split traffic") end'
}
for svc in "$api" "$web"; do
  old[$svc]=$(active "$svc")
  echo "$project / $region / $svc currently serves ${old[$svc]}"
  mkdir "$work/$svc"
  printf ".git/\n" > "$work/$svc/.gcloudignore"
done
apiurl="https://$api-$number.$region.run.app"
echo "1/3 Preparing API"
git archive "$release" services packages/contracts/python/dep_contracts corpus fixtures governance | tar -x -C "$work/$api"
mv "$work/$api/packages/contracts/python/dep_contracts" "$work/$api/"
cat > "$work/requirements.txt" <<'REQ'
annotated-doc==0.0.7
annotated-types==0.9.0
anyio==4.17.0
certifi==2026.11.20
click==8.5.1
fastapi==0.170.6
h11==0.16.0
httpcore==1.0.9
httptools==0.9.0
httpx==0.29.0
idna==3.22
opentelemetry-api==1.46.2
pydantic==2.14.4
pydantic-core==2.50.5
python-dotenv==1.2.5
pyyaml==6.0.5
starlette==1.11.2
typing-extensions==4.16.0
typing-inspection==0.4.5
uvicorn==0.58.0
uvloop==0.24.0 ; platform_python_implementation != 'PyPy' and sys_platform != 'cygwin' and sys_platform != 'win32'
watchfiles==1.3.0
websockets==17.4
REQ
python3 -m pip install --disable-pip-version-check --quiet --no-compile --no-deps --target "$work/$api" \
  --platform manylinux_2_28_x86_64 --platform manylinux_2_17_x86_64 --platform manylinux2014_x86_64 \
  --only-binary=:all: --implementation cp --python-version 3.13 --abi cp313 -r "$work/requirements.txt"
echo "2/3 Preparing website"
mkdir "$work/src"
git archive "$release" apps/web packages/contracts/ts fixtures | tar -x -C "$work/src"
(
  cd "$work/src/apps/web"
  sed -i '/const nextConfig = {/a\  output: "standalone",' next.config.mjs
  export NEXT_TELEMETRY_DISABLED=1 BACKEND_INTERNAL_URL="$apiurl" NEXT_PUBLIC_USE_FIXTURES=false
  npm ci --no-fund --no-audit --loglevel=error
  npm run build
  cp -a .next/standalone/. "$work/$web/"
  cp -a .next/static "$work/$web/.next/"
  test -s "$work/$web/server.js"
  sed -i "s/process.env.HOSTNAME || '0.0.0.0'/'0.0.0.0'/" "$work/$web/server.js"
)
echo "3/3 Staging both services before switching traffic"
stage() {
  local svc=$1 suffix="rw-$(date +%s)-$RANDOM"
  shift
  new[$svc]="$svc-$suffix"
  gcloud beta run deploy "$svc" --source="$work/$svc" --no-traffic --revision-suffix="$suffix" \
    --project="$project" --region="$region" --no-build --quiet "$@"
  [[ $(run services describe "$svc" --format='value(status.latestReadyRevisionName)') == "${new[$svc]}" ]]
}
stage "$api" --base-image=python313 --command=python3 --args=-m,services.api --update-env-vars=GEODATA_MODE=live,GEODATA_CACHE_PATH=/tmp/myblock.sqlite
stage "$web" --base-image=nodejs22 --command=node --args=server.js --update-env-vars="BACKEND_INTERNAL_URL=$apiurl"
changed=()
rollback() {
  local code=$? svc
  trap - EXIT
  if ((code != 0)); then
    echo 'Release failed. Checking rollback.' >&2
    for svc in "${changed[@]}"; do
      if [[ $(active "$svc") == "${new[$svc]}" ]]; then
        run services update-traffic "$svc" --to-revisions="${old[$svc]}=100" || echo "Manual rollback needed for $svc" >&2
      fi
    done
  fi
  rm -rf -- "$work"
  exit "$code"
}
trap rollback EXIT
promote() {
  local svc=$1
  [[ $(active "$svc") == "${old[$svc]}" ]]
  changed=("$svc" "${changed[@]}")
  run services update-traffic "$svc" --to-revisions="${new[$svc]}=100"
}
probe() {
  curl -fsS --max-time 45 -H 'Content-Type: application/json' \
    -d '{"sudden_unexpected_leak":true,"bill_exceeds_normal_usage":true,"leak_repaired_with_proof":true}' \
    "$1/api/v1/rules/leak-forgiveness" | jq -e '.rule_id == "DEP-LEAK-2026-VERIFY"' >/dev/null
}
verify_web() {
  curl -fsS --max-time 45 "$public/" | grep -F 'What do you need help with?' >/dev/null && probe "$public"
}
retry() {
  for attempt in 1 2 3 4 5; do
    if "$@"; then return 0; fi
    sleep 5
  done
  return 1
}
promote "$api"
retry probe "$apiurl"
promote "$web"
retry verify_web
echo "DEPLOYED AND VERIFIED $public"
