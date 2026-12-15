# トリクルのリール（録音 → 縦動画）

12/15 にクラウドの Claude が作った「光化門マーケット」リール v1 の作り方。
**Shota から「前の作り方と違う」と言われている**（前の作り方は Shota の PC の Claude Code にある）。
作り直すときは、前の作り方を Notion で確認してから。

## ファイル

- `make_video.py` 縦 1080×1920・30fps の動画を作る。`python make_video.py spec.json out.mp4`
  - 上にタイトル 2 段、真ん中に写真（ゆっくりズーム・背景はぼかし）、下に字幕、写真の右下に出典
  - `PREVIEW=3,10.5 python make_video.py spec.json out.mp4` で静止画だけ書き出す
- `spec.json` 場面の一覧（どの録音の何秒から何秒・写真・字幕・出典）
- `stt.py` faster-whisper（medium）で文字起こし。単語ごとの時刻も取る
- `transcript_gwanghwamun.json` 録音 5 本の文字起こし結果

## リポジトリに置いていないもの（公開リポジトリのため）

- `audio/` Shota の録音 5 本（m4a）。新しいセッションでは Shota に送り直してもらう
- `src/` 写真。ソウル観光財団の報道写真（img01〜12）と料理の CC ライセンス写真（food31〜36）。
  出典は `spec.json` の `credit` に書いてある
