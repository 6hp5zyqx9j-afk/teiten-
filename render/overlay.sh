# 枝で変わった分だけを、最新の main に重ねる。使い方: overlay.sh <sha> <フォルダ> …。変わった名前を changed.txt に書く
set -e; SHA=$1; shift; B=$(git merge-base origin/main "$SHA")
git diff --name-only --diff-filter=d "$B" "$SHA" -- "$@" | while read -r f; do git checkout -q "$SHA" -- "$f"; done
git diff --name-only --diff-filter=D "$B" "$SHA" -- "$@" | while read -r f; do git rm -q --ignore-unmatch "$f"; done
git diff --name-only "$B" "$SHA" -- "$1" > changed_files.txt; grep '\.py$' changed_files.txt | xargs -r -n1 basename | sed 's/\.py$//' > changed.txt || true; cat changed_files.txt
