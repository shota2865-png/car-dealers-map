"""queue.json の次の投稿を Instagram に出す（GitHub Actions から 1 回 1 本）。
Instagram API（Instagram ログイン）を使う。鍵は環境変数 TRICKLE_IG_TOKEN。
"""
import os, sys, json, time, datetime as dt, pathlib, urllib.request, urllib.parse

API = 'https://graph.instagram.com/v22.0'
RAW = 'https://raw.githubusercontent.com/{repo}/{ref}/'
HERE = pathlib.Path(__file__).parent
JST = dt.timezone(dt.timedelta(hours=9))


def call(method, path, **params):
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    if method == 'GET':
        req = urllib.request.Request(url + '?' + data.decode())
    else:
        req = urllib.request.Request(url, data=data, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors='replace')
        body = body.replace(params.get('access_token', '@@'), '***')
        raise SystemExit(f"API エラー {e.code} ({path}): {body}")


def next_item(queue, posted, today):
    for item in queue:
        if item['id'] in posted:
            continue
        if item.get('expires') and item['expires'] < today:
            posted[item['id']] = {'skipped': 'expired', 'at': today}
            continue
        return item
    return None


def main():
    token = os.environ.get('TRICKLE_IG_TOKEN')
    dry = '--dry' in sys.argv
    queue = json.loads((HERE / 'queue.json').read_text())
    pp = HERE / 'posted.json'
    posted = json.loads(pp.read_text()) if pp.exists() else {}
    today = dt.datetime.now(JST).strftime('%Y-%m-%d')
    item = next_item(queue, posted, today)
    left = sum(1 for x in queue if x['id'] not in posted)
    print(f"残り {left} 本")
    if not item:
        pp.write_text(json.dumps(posted, ensure_ascii=False, indent=1))
        print('出す投稿がありません')
        return
    base = RAW.format(repo=os.environ.get('GITHUB_REPOSITORY', 'shota2865-png/car-dealers-map'),
                      ref=os.environ.get('TRICKLE_REF', 'main'))
    urls = [base + p for p in item['images']]
    print('次:', item['id'], item['title'], len(urls), '枚')
    if dry:
        print('\n'.join(urls)); print(item['caption']); return
    if not token:
        raise SystemExit('TRICKLE_IG_TOKEN がありません（GitHub の Secrets に登録してください）')
    me = call('GET', 'me', fields='user_id,username', access_token=token)
    uid = me.get('user_id') or me['id']
    kids = []
    for u in urls:
        r = call('POST', f'{uid}/media', image_url=u, is_carousel_item='true', access_token=token)
        kids.append(r['id'])
    if len(kids) == 1:
        raise SystemExit('画像が1枚だけの投稿は未対応')
    c = call('POST', f'{uid}/media', media_type='CAROUSEL', children=','.join(kids),
             caption=item['caption'], access_token=token)
    for _ in range(30):
        st = call('GET', c['id'], fields='status_code', access_token=token).get('status_code')
        if st == 'FINISHED':
            break
        if st in ('ERROR', 'EXPIRED'):
            raise SystemExit(f'Instagram 側で準備に失敗: {st}')
        time.sleep(5)
    pub = call('POST', f'{uid}/media_publish', creation_id=c['id'], access_token=token)
    posted[item['id']] = {'media_id': pub['id'], 'at': dt.datetime.now(JST).isoformat(timespec='minutes'),
                          'account': me.get('username')}
    pp.write_text(json.dumps(posted, ensure_ascii=False, indent=1))
    print('投稿しました:', item['title'], pub['id'])


if __name__ == '__main__':
    main()
