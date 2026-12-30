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
  git archive "$release" | tar -x -C "$work/$svc"
  # Only committed files are extracted. Include the contracts, web source and Dockerfiles.
  printf '.git/\n' > "$work/$svc/.gcloudignore"
done
apiurl="https://$api-$number.$region.run.app"
sed -e 's|astral-sh/uv:0.5|astral-sh/uv:0.13.15|' \
    -e 's|^CMD .*|CMD ["env", "PATH=/app/.venv/bin:/usr/local/bin:/usr/bin:/bin", "python", "-m", "services.api"]|' \
    "$work/$api/Dockerfile.api" > "$work/$api/Dockerfile"
sed -e "s|http://api:8000|$apiurl|g" \
    -e 's|^CMD .*|CMD ["npm", "run", "start", "--", "-H", "0.0.0.0"]|' \
    "$work/$web/Dockerfile.web" > "$work/$web/Dockerfile"
stage() {
  local svc=$1 suffix="rw-$(date +%s)-$RANDOM"
  shift
  new[$svc]="$svc-$suffix"
  run deploy "$svc" --source="$work/$svc" --no-traffic --revision-suffix="$suffix" "$@"
  [[ $(run services describe "$svc" --format='value(status.latestReadyRevisionName)') == "${new[$svc]}" ]]
}
stage "$api" --update-env-vars=GEODATA_MODE=live
stage "$web" --update-env-vars="BACKEND_INTERNAL_URL=$apiurl"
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
