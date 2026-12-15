# トリクル（@trip_clue）画像投稿

韓国旅行の情報を、1日5本のカルーセル画像（1080×1350）にして Postiz で Instagram に予約する。

- `posts.py` 投稿の中身（表紙・各ページ・本文・タグ）。事実は公式で確かめたものだけ
- `render.py` 投稿ごとに HTML を `out/NN/` に書き出す（字は yt-econ のフォントを使う）
- `shoot.cjs` HTML を JPEG にする（`NODE_PATH=$(npm root -g) node shoot.cjs`）
- `schedule.py <InstagramのintegrationID>` 画像を Postiz にあげて予約する。済んだものは `done.json` に記録

投稿時刻（日本時間）: 7:30 / 12:00 / 17:30 / 20:00 / 22:00。
12/16〜12/25 の 50 本は posts.py。12/26 からは毎日の定期実行で、次の日の 5 本を作って足す。
