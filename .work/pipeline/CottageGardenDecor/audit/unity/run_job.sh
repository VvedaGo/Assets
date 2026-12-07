#!/usr/bin/env bash
# run_job.sh <file.cs> : submit C# body as a detached eval job in this project's Editor and poll until done.
set -u
j=$(unity command eval --project-path . --no-banner --detach "$(cat "$1")" 2>&1 | grep -o '[0-9a-f]\{32\}' | head -1)
[ -z "$j" ] && { echo "submit failed"; exit 1; }
for i in $(seq 1 600); do
  s=$(unity job status "$j" --project-path . --no-banner --format json 2>&1)
  echo "$s" | grep -q '"state": "\(completed\|failed\|cancelled\)"' && break
  sleep 2
done
echo "$s" | python -c "import sys,json; d=json.load(sys.stdin)['data']; r=d.get('result') or {}; print(d['state']); print(r.get('result') or r.get('error') or d.get('error') or r)"
