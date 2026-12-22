# teiten-

『定点観測』の撮影係。毎日、明日と明後日に映る場面だけを Blender で撮り、`days` ブランチに置く。

- `world/widget_template.js` 住人の生活の予定表とウィジェット。`world/plan.js` がその日に要る場面と、天気・熟れ具合・植物・散らかりを決める
- `render/shoot.py` 撮影、`render/grade.py` 監視カメラ風の加工、`render/publish.py` まとめ
- モデルはここに置かない。秘密の設定 `TEITEN_ICLOUD`（共有リンク）から毎回受け取る
- 撮れなかった日は、ウィジェットが撮り置きの写真で動く
