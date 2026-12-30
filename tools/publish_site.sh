#!/bin/bash
# Puts web/ from the current commit on the gh-pages branch, which GitHub Pages serves.
set -e
cd "$(dirname "$0")/.."
git fetch -q origin gh-pages 2>/dev/null && P="-p FETCH_HEAD" || P=""
export GIT_INDEX_FILE="$(mktemp -u)"
git read-tree HEAD:web
git update-index --add --cacheinfo "100644,$(printf '' | git hash-object -w --stdin),.nojekyll"
C=$(git commit-tree "$(git write-tree)" $P -m "Site from $(git rev-parse --short HEAD)")
rm -f "$GIT_INDEX_FILE"
git push origin "$C:refs/heads/gh-pages"
