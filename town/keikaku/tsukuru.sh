# 設計（sekkei.py）から、街の表（chizu.json.gz、takasa.npz）を作り直す。約2分。使い方: bash town/keikaku/tsukuru.sh 途中の物の置き場
set -e; cd "$(dirname "$0")"; O=${1:-/tmp/nashino}; mkdir -p "$O"; P=${PYTHON:-python3}
$P kumi.py "$O"; $P shikichi.py "$O"; $P tsukai.py "$O"; $P kakidasu.py "$O"
