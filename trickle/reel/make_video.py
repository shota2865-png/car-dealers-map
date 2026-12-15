"""トリクルのリール: 録音 + 場面ごとの写真 + タイトル + 字幕 → mp4（1080x1920, 30fps）
使い方: python make_video.py spec.json out.mp4
spec: {"audio":[...], "gap":0.2, "title":["1行目","2行目"], "credit":"...",
       "scenes":[{"file":i, "t0":s, "t1":e, "img":"path", "text":"1行目\n2行目", "focus":[x,y]}]}
  file は audio の番号、t0/t1 はその録音の中の秒。
"""
import json, os, sys, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../yt-econ/assets/fonts/') + 'NotoSansJP-Black.ttf'
FONT_B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../yt-econ/assets/fonts/') + 'NotoSansJP-Bold.ttf'
ACC = (255, 107, 74)
YEL = (255, 222, 60)

spec = json.load(open(sys.argv[1]))
VOICE = os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])), 'voice.wav')  # つないだ声の一時ファイル
out = sys.argv[2]
gap = spec.get('gap', 0.2)

def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)

durs = [dur(a) for a in spec['audio']]
offs, t = [], 0.0
for d in durs:
    offs.append(t); t += d + gap
total = t - gap + 0.6

# 音声をつなぐ
filt = ''.join(f'[{i}:a]aresample=44100,apad=pad_dur={gap if i < len(durs)-1 else 0.6}[a{i}];' for i in range(len(durs)))
filt += ''.join(f'[a{i}]' for i in range(len(durs))) + f'concat=n={len(durs)}:v=0:a=1,loudnorm=I=-14:TP=-1.5[a]'
subprocess.run(['ffmpeg', '-y', '-v', 'error'] + sum([['-i', a] for a in spec['audio']], []) +
               ['-filter_complex', filt, '-map', '[a]', VOICE], check=True)

scenes = []
for s in spec['scenes']:
    a = offs[s['file']] + s['t0']; b = offs[s['file']] + s['t1']
    scenes.append(dict(s, a=a, b=b))
for i in range(len(scenes) - 1):
    scenes[i]['b'] = scenes[i + 1]['a']   # すき間なく
scenes[0]['a'] = 0; scenes[-1]['b'] = total

def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)

def text_layer(lines, size, fill, stroke=10, stroke_fill=(0, 0, 0), maxw=1000):
    """中央ぞろえの文字（太い縁取り）。行ごとに幅を合わせる。"""
    imgs = []
    for ln in lines:
        f = font(size)
        while f.getlength(ln) > maxw and f.size > 40:
            f = font(f.size - 4)
        bb = f.getbbox(ln, stroke_width=stroke)
        im = Image.new('RGBA', (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((-bb[0] + 2, -bb[1] + 2), ln, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        imgs.append(im)
    h = sum(i.height for i in imgs) + 14 * (len(imgs) - 1)
    lay = Image.new('RGBA', (W, h), (0, 0, 0, 0)); y = 0
    for im in imgs:
        lay.alpha_composite(im, ((W - im.width) // 2, y)); y += im.height + 14
    return lay

# 固定のタイトル（上）
title = Image.new('RGBA', (W, 330), (0, 0, 0, 0))
d = ImageDraw.Draw(title)
tl = spec['title']
t1 = text_layer([tl[0]], 64, (255, 255, 255), stroke=0)
band = Image.new('RGBA', (t1.width, t1.height + 30), (0, 0, 0, 0))
pad = 36
bw = max(font(64).getlength(tl[0]) + pad * 2, 300)
ImageDraw.Draw(title).rounded_rectangle(((W - bw) / 2, 70, (W + bw) / 2, 70 + t1.height + 34), radius=20, fill=ACC + (255,))
title.alpha_composite(t1, (0, 70 + 17))
t2 = text_layer([tl[1]], 104, YEL, stroke=12)
title.alpha_composite(t2, (0, 70 + t1.height + 50))
credit = text_layer([spec.get('credit', '')], 26, (255, 255, 255), stroke=4)
handle = text_layer(['トリクル @trip_clue'], 30, (255, 255, 255), stroke=5)

PH_TOP, PH_H = 420, 900   # 写真の枠

cache = {}
def load(path):
    if path not in cache:
        im = Image.open(path).convert('RGB')
        bg = im.copy(); r = max(W / bg.width, H / bg.height)
        bg = bg.resize((math.ceil(bg.width * r), math.ceil(bg.height * r)))
        bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
        bg = bg.filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * 0.45))
        cache[path] = (im, bg)
    return cache[path]

caps = {}
def cap(text):
    if text not in caps:
        caps[text] = text_layer(text.split('\n'), 84, (255, 255, 255), stroke=12, maxw=1010)
    return caps[text]

def frame(t):
    s = next((x for x in scenes if x['a'] <= t < x['b']), scenes[-1])
    im, bg = load(s['img'])
    p = (t - s['a']) / max(s['b'] - s['a'], 0.1)
    z = 1.0 + 0.08 * p
    fx, fy = s.get('focus', [0.5, 0.5])
    # 写真を枠（W x PH_H）いっぱいに
    r = max(W / im.width, PH_H / im.height) * z
    sw, sh = W / r, PH_H / r
    cx = min(max(fx * im.width, sw / 2), im.width - sw / 2)
    cy = min(max(fy * im.height, sh / 2), im.height - sh / 2)
    ph = im.crop((int(cx - sw / 2), int(cy - sh / 2), int(cx + sw / 2), int(cy + sh / 2))).resize((W, PH_H), Image.BILINEAR)
    fr = bg.copy().convert('RGBA')
    fr.paste(ph, (0, PH_TOP))
    fr.alpha_composite(title, (0, 0))
    c = cap(s['text'])
    fr.alpha_composite(c, (0, PH_TOP + PH_H + 70))
    fr.alpha_composite(handle, (0, H - 150))
    if s.get('credit'):
        fr.alpha_composite(text_layer([s['credit']], 24, (230, 230, 230), stroke=4), (0, PH_TOP + PH_H - 44))
    return fr.convert('RGB')

import os
if os.environ.get('PREVIEW'):
    for k,tt in enumerate(map(float, os.environ['PREVIEW'].split(','))):
        frame(tt).save(f'prev{k}.jpg')
    sys.exit()
n = int(total * FPS)
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', VOICE, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                       '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for k in range(n):
    ff.stdin.write(frame(k / FPS).tobytes())
ff.stdin.close(); ff.wait()
print('done', out, round(total, 1), 's')
