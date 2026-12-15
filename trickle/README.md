# トリクル（@trip_clue）画像投稿

韓国旅行の情報を、カルーセル画像（1080×1350）にして Instagram に 1 日 5 本出す。お金はかからない。

## 流れ
1. `posts.py` に投稿の中身を書く（事実は公式・報道で確かめたものだけ）
2. `python render.py` で `out/NN/*.html`、`NODE_PATH=$(npm root -g) node shoot.cjs` で JPEG にする
3. `python build_queue.py out` で `images/` に移して `queue.json` の後ろに足す
4. 作業ブランチ claude/friendly-einstein-4zvuo1 に push すると（ワークフロー自体は main にある）、`.github/workflows/trickle-instagram.yml` が日本時間 7:30 / 12:00 / 17:30 / 20:00 / 22:00 に 1 本ずつ出す
   - 出したものは `posted.json` に記録。`expires` を過ぎた投稿は出さずに飛ばす

## 鍵
GitHub の Secrets に `TRICKLE_IG_TOKEN`（Instagram API・Instagram ログインの長期トークン）。60 日で切れるので作り直す。
