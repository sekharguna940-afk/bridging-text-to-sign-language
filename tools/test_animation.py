import requests
import re
import sys

s = requests.Session()
base = 'http://127.0.0.1:8083' # sever address

try:
    print('STEP: signup')
    r = s.post(base + '/signup', data={'username':'testuser','password':'testpass'}, allow_redirects=True, timeout=5)
    print('signup', r.status_code, 'len', len(r.text))

    print('STEP: login')
    r = s.post(base + '/login', data={'username':'testuser','password':'testpass'}, allow_redirects=True, timeout=5)
    print('login', r.status_code, 'len', len(r.text))

    print('STEP: post animation')
    r = s.post(base + '/animation', data={'sen':'Hello You'}, allow_redirects=True, timeout=5)
    print('animation post', r.status_code, 'len', len(r.text))

    html = r.text
    # extract only li elements inside the ul with id="list"
    m = re.search(r'<ul[^>]*id=["\']list["\'][^>]*>(.*?)</ul>', html, re.S)
    if m:
        inner = m.group(1)
        items = re.findall(r'<li[^>]*>(.*?)</li>', inner, re.S)
    else:
        items = []
    items = [it.strip() for it in items]
    print('words:', items)

    if items:
        first = items[0]
        url = base + '/static/' + first + '.mp4'
        print('STEP: fetch mp4', url)
        rr = s.get(url, timeout=5)
        print('mp4 check', url, rr.status_code, 'len', len(rr.content))
    else:
        print('no items found in response')
except Exception as e:
    print('ERROR', e)
    sys.exit(1)
