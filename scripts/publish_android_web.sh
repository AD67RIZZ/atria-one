#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
src="$(git rev-parse HEAD)"
channel=android-approved
# Never publish a stale main build. Test bootstrap is explicitly limited to the preview branch.
if [ "$GITHUB_REF" = refs/heads/main ] || [ "$GITHUB_REF" = refs/heads/upgrade/compact-secure-v6 ]; then
  [ "$(git ls-remote origin "$GITHUB_REF" | cut -f1)" = "$src" ] || { echo "New source commit exists; skipping stale publication"; exit 0; }
elif [ "$GITHUB_REF" = refs/heads/test/android-6.2 ]; then
  if git ls-remote --exit-code origin "refs/heads/$channel" >/dev/null; then echo "Bootstrap already published"; exit 0; fi
else
  echo "Publication rejected for unapproved branch"; exit 1
fi
tmp="$(mktemp -d)"
trap 'git worktree remove --force "$tmp/channel" 2>/dev/null || true; rm -rf "$tmp"' EXIT
python3 scripts/prepare_android_web.py "$tmp/site"
python3 - "$tmp" "$src" "$GITHUB_RUN_ID" <<'PY'
from pathlib import Path
import sys, hashlib, json, re
root=Path(sys.argv[1])
site=root/"site"
version=json.loads((site/"release.json").read_text())["version"]
assert re.fullmatch(r"\d{1,6}\.\d{1,6}\.\d{1,6}",version)
paths=sorted(p for p in site.rglob("*") if p.is_file())
assert len(paths)<=4096
total=0
lines=["ATRIA-ANDROID-WEB-1",f"version\t{version}",f"sequence\t{sys.argv[3]}",f"source\t{sys.argv[2]}"]
for p in paths:
    name=p.relative_to(site).as_posix()
    assert re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*(/[A-Za-z0-9_-][A-Za-z0-9_.-]*)*",name) and ".." not in name
    data=p.read_bytes()
    total+=len(data)
    assert len(data)<=16*1024*1024 and total<=96*1024*1024
    lines.append(f"{name}\t{hashlib.sha256(data).hexdigest()}\t{len(data)}")
(root/"manifest.tsv").write_text("\n".join(lines)+"\n")
print("Prepared",version,len(paths),"files",total,"bytes")
PY
if git ls-remote --exit-code origin "refs/heads/$channel" >/dev/null; then
  git fetch origin "refs/heads/$channel"
  git worktree add --detach "$tmp/channel" FETCH_HEAD
else
  git worktree add --detach "$tmp/channel" HEAD
fi
cd "$tmp/channel"
if [ -f manifest.tsv ]; then
  previous="$(awk -F '\t' '$1=="sequence"{print $2}' manifest.tsv)"
  if [ "$previous" -ge "$GITHUB_RUN_ID" ]; then echo "A newer update is already published"; exit 0; fi
  python3 - "$tmp/manifest.tsv" manifest.tsv <<'PY'
import sys
from pathlib import Path
version=lambda p: tuple(map(int,Path(p).read_text().splitlines()[1].split("\t")[1].split(".")))
if version(sys.argv[1]) < version(sys.argv[2]): raise SystemExit("Rejecting an older app version")
PY
fi
git rm -rf --ignore-unmatch .
cp -r "$tmp/site" .
cp "$tmp/manifest.tsv" .
git add site manifest.tsv
git -c user.name="Atria approved updates" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" commit -m "Approved Atria web snapshot $GITHUB_RUN_ID"
git push origin "HEAD:refs/heads/$channel"
