import os
from playwright.sync_api import sync_playwright
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = '/workspace/downloads/wedding-money-pins-user-2026-12-01'
os.makedirs(OUT, exist_ok=True)

jobs = [('pin-a-bridal-fair.html', 'pin-a-bridal-fair-0yen.jpg'),
        ('pin-b-paper-items.html', 'pin-b-paper-items-diff41k.jpg'),
        ('pin-c-wedding-cost.html', 'pin-c-wedding-cost-60-80.jpg'),
        ('pin-d-maedori.html', 'pin-d-maedori-3items.jpg'),
        ('pin-e-timeline.html', 'pin-e-timeline-cut.jpg')]

with sync_playwright() as p:
    b = p.chromium.launch(args=['--font-render-hinting=none'])
    for html, out in jobs:
        pg = b.new_page(viewport={'width': 1000, 'height': 1500}, device_scale_factor=1.5)
        pg.goto('file://' + os.path.join(BASE, html))
        pg.wait_for_timeout(700)
        pg.evaluate('document.fonts.ready.then(()=>true)')
        pg.wait_for_timeout(1500)
        res = pg.evaluate('''()=>{const pin=document.getElementById('pin');const pr=pin.getBoundingClientRect();const o=[];
          pin.querySelectorAll('*').forEach(el=>{const r=el.getBoundingClientRect();if(!r.width||!r.height)return;
            if(r.left<pr.left-.6||r.right>pr.right+.6||r.top<pr.top-.6||r.bottom>pr.bottom+.6)
              o.push({box:el.tagName+'.'+el.className,l:Math.round(r.left-pr.left),r:Math.round(r.right-pr.left)});
            if(el.scrollWidth-el.clientWidth>1&&getComputedStyle(el).overflow!=='hidden')
              o.push({text:el.tagName+'.'+el.className,over:el.scrollWidth-el.clientWidth,txt:(el.innerText||'').slice(0,20)});
            if(el.scrollHeight-el.clientHeight>1&&getComputedStyle(el).overflow!=='hidden'&&el.id!=='pin')
              o.push({vtext:el.tagName+'.'+el.className,over:el.scrollHeight-el.clientHeight});});
          return o;}''')
        print(html, 'issues:', res)
        tmp = os.path.join(BASE, '_' + out)
        pg.locator('#pin').screenshot(path=tmp.replace('.jpg', '.png'))
        im = Image.open(tmp.replace('.jpg', '.png')).convert('RGB').resize((1000, 1500), Image.LANCZOS)
        im.save(os.path.join(OUT, out), quality=88, optimize=True)
        print('saved', out, os.path.getsize(os.path.join(OUT, out)) // 1024, 'KB')
        pg.close()
    b.close()
