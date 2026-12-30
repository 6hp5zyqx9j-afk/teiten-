# となりの街を1つ作る。使い方: bash town/keikaku/machi.sh 名前（town/machi/名前/sekkei.py）。先に作った街が先
set -e; cd "$(dirname "$0")"; export MACHI=$1; O=${2:-/tmp/machi_$1}; mkdir -p "$O"; P=${PYTHON:-python3}
for s in kumi shikichi tsukai kakidasu; do $P $s.py "$O"; done
