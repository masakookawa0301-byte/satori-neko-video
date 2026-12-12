# さとり猫の煩悩の三枚おろし　試作12・冬

[確認用MP4](../../../完成動画/04_sanmai_preview_12.mp4) ｜ [原画](../../../anime_work/04_sanmai/winter12/) ｜ [各動作の開始フレーム](../../../anime_work/04_sanmai/winter12/cues.json)

24fpsで1119フレーム、46.625秒。0始まり。自動中割りなし。原画の保持は主に2〜3フレーム。止めは長めに取った。承認前の通し版。

| 秒 | 場面と見どころ | 作画 |
|---|---|---|
| 0〜7.54 | 合掌、冬の町、ハートの魚と網 | winter_open.py と town.py |
| 7.54〜12.71 | 4人と瓶。最後の紫だけ引き返す | town.py |
| 12.71〜16.54 | 魚籠、鉢巻き、砥石 | kitchen.py と town.py |
| 16.54〜21.79 | 紫の魚、鱗、両側のエラの後ろ、頭、腹、水洗い | motion.py と kitchen.py |
| 21.79〜32.04 | 腹と背、身がめくれる、返す、反対側、二枚の身と中骨、腹骨 | motion.py と kitchen.py |
| 32.04〜35.96 | 同じ二枚を七輪へ。手前の身が遅れて網に着く | fire.py |
| 35.96〜40.63 | ひと口、お腹をぽんぽん | ending.py |
| 40.63〜46.63 | 雪の月夜へ四匹が泳ぐ | ending.py |

魚の顔としっぽの見本は opening.png。町の四匹目には紫の子を青緑にした色違いも使う。町・鉢巻き・砥石には以前の原画を一部再使用。調理の絵と食卓は新規。10秒試作の作画と音を基に、動作ごとの音の位置を調整した。血や内臓は見せず腹を開けて水洗いに飛ぶ。腹骨をすくう動作は片身で代表し、細かな下処理や配膳は省略した。次回は頭を外して寄るときの身の厚みと、反対側の皮から中骨が見えるカットへの向きのつながりを点検する。

## 再現

LinuxのPython 3、Pillow、NumPy、SciPy、librsvg-2、Cairo、FFmpeg（libx264とAAC）が必要。リポジトリ直下で実行。既存ファイルに触れないよう専用の新規作業先を使う。

```bash
dst="$(mktemp -d)"
python3 scripts/anime/sanmai12/render12.py "$dst"
bash scripts/anime/sanmai12/join.sh "$dst"
ffprobe -hide_banner "$dst/full.mp4"
```

変更した区間は render12.py の作業先の後に intro、market、cut、grill、ending の該当名を渡して再描画できる。join.sh は5区間の開始フレームと長さを読み、score.py で音を再構築する。音は48kHzのステレオ。1フレームに2000サンプルを割り当てる。冒頭は winter_open.py と opening.wav、七輪は public/audio/juwa.wav と合成した炭の音を使用。
