# 第4話「さとり猫の煩悩の三枚おろし」冬の試作17

[字幕入り本編](../../../完成動画/04_sanmai_preview_17.mp4) ｜ [字幕原稿](../../../完成動画/04_sanmai_preview_17.srt) ｜ [四人と猫の台詞を見比べる](../../../anime_work/04_sanmai/winter17/lines.jpg) ｜ [フレーム表](../../../anime_work/04_sanmai/winter17/cues.json) ｜ [音の検品](../../../anime_work/04_sanmai/winter17/sound.csv)

本人確認用。試作16の「会いたい」だけで煩悩に見えるか、という指摘を受けた。四人とも、欲がちょっと行き過ぎてしまう瞬間に台詞を合わせた。絵、動きの長さ、音は前版を継承。

| 開始 | 台詞 | 画面で起きること |
| --- | --- | --- |
| 7.75秒 | 「私だけ見てて」 | ハートから桃色の魚が飛び出す。 |
| 15.17秒 | 「全員に好かれたい」 | 考えがこんがらがる。 |
| 16.79秒 | 「隣より一枚多く」 | 小判が積み上がる。 |
| 18.25秒 | 「これで最後」 | 紫の魚がスマホから離れかける。 |
| 19.33秒 | 「…もう一本。」 | 二度目の通知で引き返す。 |
| 24.38秒 | 「もう一本」を、三枚に。 | 紫の魚がまな板に乗る。 |
| 48.79秒 | …もう一切れ。 | 満腹の猫も、また焼き魚を思い浮かべている。 |

## 書き出し

[試作16の環境と素材](../sanmai16/README.md) を使う。リポジトリ直下から実行する。

```bash
dst="$(mktemp -d)"
python3 scripts/anime/sanmai17/render17.py "$dst"
bash scripts/anime/sanmai17/join.sh "$dst"
python3 scripts/anime/sanmai17/check.py "$dst"
```

出力は full.mp4、sanmai.srt、lines.jpg と検品用の review。MP4には字幕を焼き込み済み。SRTは別編集用。改稿箇所は render17.py の WORDS で管理。F464で台詞を切り替えるために jar3 の途中に again を追加した。字幕の文言だけを直す場合は対象区間を指定して再描画する。今回は intro、market、head の三つ。試作16の carve、grill、ending の各MP4とJSONは変更せず再利用した。

字幕は [Yuji Syuku](https://github.com/google/fonts/tree/main/ofl/yujisyuku) の必要な文字を [SIL Open Font License](fonts/OFL.txt) とともに収録した。文字を追加するときは fontTools を使い、`python3 scripts/anime/sanmai17/fonts/subset.py YujiSyuku-Regular.ttf` で更新する。題字は試作16のまま。

## 検品

- 題字を含むSRT全15項目と映像用の台詞表を照合。四人の顔、吹き出し、スマホ、まな板の魚との重なり、二度目の通知の前後を確認した。スマホの二言は約1秒ずつなので、読みやすさは本人確認待ち。
- 全1345フレームの表示時刻が24fpsの間隔で並ぶことを照合。試作16と同じ56.04秒。AAC音声のハッシュは試作16と一致。音量ピークの照合結果も同じで、網の場面は捕獲音より2コマ後の跳ねる音が強い。
- Chromiumで音付きと無音の両方を等速で最後まで再生した。二本同時の再生では各2コマの表示落ちがあり、音付き単独で再確認すると全1345コマが表示された。
