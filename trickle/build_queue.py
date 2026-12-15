"""out/NN/*.jpg を images/ に移し、queue.json に投稿を足す（すでにある id は足さない）。"""
import sys, json, shutil, pathlib
sys.path.insert(0, '.')
from posts import P, COMMON_TAGS
EXPIRES = {1: '2026-12-25', 2: '2027-01-10', 10: '2027-02-13', 31: '2026-12-22', 35: '2027-02-10',
           41: '2026-12-31', 42: '2027-01-31', 44: '2027-01-31', 46: '2027-01-10'}
src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'out')
qp = pathlib.Path('queue.json')
q = json.loads(qp.read_text()) if qp.exists() else []
have = {x['id'] for x in q}
for i, post in enumerate(P, 1):
    pid = f"{i:03d}"
    if pid in have or not (src / f"{i:02d}").exists():
        continue
    dst = pathlib.Path('images') / pid
    dst.mkdir(parents=True, exist_ok=True)
    imgs = sorted((src / f"{i:02d}").glob('*.jpg'), key=lambda p: int(p.stem))
    for p in imgs:
        shutil.copy(p, dst / p.name)
    cap = (f"{post['cap']}\n\n保存して、旅行中に見返してね\n"
           f"情報は確かめた日のものです。出かける前に公式の案内も確認してね\n\n{post['tags']} {COMMON_TAGS}").strip()
    q.append({'id': pid, 'title': post['title'].replace('\n', ''), 'images': [f"trickle/images/{pid}/{p.name}" for p in imgs],
              'caption': cap, 'expires': post.get('expires') or EXPIRES.get(i)})
qp.write_text(json.dumps(q, ensure_ascii=False, indent=1))
print(len(q), 'in queue')
