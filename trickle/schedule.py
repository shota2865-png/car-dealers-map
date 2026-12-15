import sys, json, subprocess, datetime as dt, pathlib
sys.path.insert(0,'.')
from posts import P, COMMON_TAGS
IG = sys.argv[1]
start = dt.date(2026,12,16)
slots = [(7,30),(12,0),(17,30),(20,0),(22,0)]   # JST
JST = dt.timezone(dt.timedelta(hours=9))
done = json.load(open('done.json')) if pathlib.Path('done.json').exists() else {}
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stdout+r.stderr)
    out = r.stdout; return json.loads(out[out.index('{') if '{' in out else out.index('[') :])
for i, post in enumerate(P, 1):
    if str(i) in done: continue
    d = start + dt.timedelta(days=(i-1)//5); h,m = slots[(i-1)%5]
    when = dt.datetime(d.year,d.month,d.day,h,m,tzinfo=JST).astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    imgs = sorted(pathlib.Path(f'out/{i:02d}').glob('*.jpg'), key=lambda p:int(p.stem))
    urls = [run('postiz','upload',str(p))['path'] for p in imgs]
    text = f"{post['cap']}\n\n保存して、旅行中に見返してね\n情報は2026年12月15日に確かめたものです。出かける前に公式の案内も確認してね\n\n{post['tags']} {COMMON_TAGS}".strip()
    res = run('postiz','posts:create','-c',text,'-m',','.join(urls),'-s',when,'--settings','{"post_type":"post"}','-i',IG)
    done[str(i)] = {'when':when,'res':res}
    json.dump(done, open('done.json','w'), ensure_ascii=False, indent=1)
    print(i, when, flush=True)
