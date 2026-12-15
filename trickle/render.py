import json, sys, html, pathlib
sys.path.insert(0, '.')
from posts import P
F = '/home/user/car-dealers-map/yt-econ/assets/fonts/'
CSS = f"""
@font-face{{font-family:B;src:url('file://{F}NotoSansJP-Black.ttf')}}
@font-face{{font-family:M;src:url('file://{F}NotoSansJP-Bold.ttf')}}
*{{margin:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;background:#FFF6EA;font-family:M;color:#1d1d1f;position:relative;overflow:hidden}}
.band{{position:absolute;left:0;top:0;width:100%;height:22px;background:#FF6B4A}}
.foot{{position:absolute;bottom:48px;left:80px;right:80px;display:flex;justify-content:space-between;font-size:30px;color:#8a7f72}}
.tag{{display:inline-block;background:#FF6B4A;color:#fff;font-family:B;font-size:44px;padding:14px 34px;border-radius:999px}}
.cover{{position:absolute;left:80px;right:80px;top:250px}}
.title{{font-family:B;font-size:130px;line-height:1.25;margin-top:56px;letter-spacing:-2px;white-space:nowrap}}
.sub{{font-size:46px;margin-top:48px;color:#5a5048;border-left:10px solid #FFB547;padding-left:26px}}
.flag{{position:absolute;right:80px;bottom:150px;font-family:B;font-size:40px;color:#FF6B4A}}
.page{{position:absolute;left:80px;right:80px;top:90px;bottom:150px;display:flex;flex-direction:column;justify-content:center}}
.num{{font-family:B;font-size:40px;color:#FF6B4A}}
.h{{font-family:B;font-size:90px;white-space:nowrap;line-height:1.25;margin-top:22px;padding-bottom:30px;border-bottom:6px solid #1d1d1f}}
ul{{list-style:none;margin-top:54px;padding:0}}
li{{text-wrap:pretty;font-size:60px;line-height:1.45;margin-bottom:38px;padding-left:56px;position:relative}}
li:before{{content:'';position:absolute;left:4px;top:32px;width:26px;height:24px;border-radius:50%;background:#FFB547}}
li.ind:before{{display:none}}
.end{{position:absolute;left:80px;right:80px;top:330px;text-align:center}}
.end .big{{font-family:B;font-size:96px;line-height:1.3}}
.end .acc{{color:#FF6B4A}}
.end .s{{font-size:42px;margin-top:70px;color:#5a5048;line-height:1.6}}
"""
def page(body, foot_r=''):
    return f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body><div class=band></div>{body}<script>function fit(c){{document.querySelectorAll(c).forEach(t=>{{let f=parseFloat(getComputedStyle(t).fontSize);while(t.scrollWidth>t.clientWidth+1&&f>40){{f-=2;t.style.fontSize=f+'px'}}}})}}fit('.title');fit('.h')</script><div class=foot><span>トリクル @trip_clue</span><span>{foot_r}</span></div></body></html>"
e = html.escape
def lis(lines):
    out=[]
    for l in lines:
        ind = l.startswith('　')
        out.append(f"<li class={'ind' if ind else ''}>{e(l.strip())}</li>")
    return ''.join(out)
out = pathlib.Path('out'); out.mkdir(exist_ok=True)
only = set(int(a) for a in sys.argv[1:])
for i, post in enumerate(P, 1):
    if only and i not in only: continue
    d = out/f"{i:02d}"; d.mkdir(exist_ok=True)
    n = len(post['slides'])+2
    pages = [page(f"<div class=cover><span class=tag>{e(post['tag'])}</span><div class=title>{e(post['title']).replace(chr(10),'<br>')}</div><div class=sub>{e(post['sub'])}</div></div><div class=flag>スワイプして見てね</div>", f"1/{n}")]
    for k,(h,lines) in enumerate(post['slides'],2):
        pages.append(page(f"<div class=page><div class=num>{k-1:02d}</div><div class=h>{e(h)}</div><ul>{lis(lines)}</ul></div>", f"{k}/{n}"))
    pages.append(page("<div class=end><div class=big>保存して<br><span class=acc>旅行中に</span><br>見返してね</div><div class=s>情報は2026年12月15日に確かめたものです<br>出かける前に公式の案内も確認してね<br><br>フォローすると韓国旅行の<br>「今変わったこと」が届きます</div></div>", f"{n}/{n}"))
    for k,h in enumerate(pages,1):
        (d/f"{k}.html").write_text(h)
