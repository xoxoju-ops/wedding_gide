import os
from playwright.sync_api import sync_playwright
from PIL import Image
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = '/workspace/downloads/wedding-2026-12-02/pins'
os.makedirs(OUT, exist_ok=True)
jobs = [('pin-g-food-cost.html','pin-g-food-cost-20700.jpg'),
        ('pin-h-honeymoon.html','pin-h-honeymoon-56.3man.jpg'),
        ('pin-i-honeymoon-who-pays.html','pin-i-honeymoon-who-pays.jpg')]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--font-render-hinting=none'])
    for html, out in jobs:
        pg = b.new_page(viewport={'width':1000,'height':1500}, device_scale_factor=1.5)
        pg.goto('file://' + os.path.join(BASE, html))
        pg.wait_for_timeout(2500)
        res = pg.evaluate('''()=>{const pin=document.getElementById('pin');const pr=pin.getBoundingClientRect();const o=[];
          pin.querySelectorAll('*').forEach(el=>{const r=el.getBoundingClientRect();if(!r.width||!r.height)return;
            if(r.left<pr.left-.6||r.right>pr.right+.6||r.top<pr.top-.6||r.bottom>pr.bottom+.6)
              o.push({box:el.tagName+'.'+el.className,l:Math.round(r.left-pr.left),r:Math.round(r.right-pr.left),t:Math.round(r.top-pr.top),b:Math.round(r.bottom-pr.top)});});
          return o;}''')
        print(html,'issues:',res)
        tmp = os.path.join(BASE,'_'+out.replace('.jpg','.png'))
        pg.locator('#pin').screenshot(path=tmp)
        im = Image.open(tmp).convert('RGB').resize((1000,1500), Image.LANCZOS)
        im.save(os.path.join(OUT,out), quality=90, optimize=True)
        print('saved',out,os.path.getsize(os.path.join(OUT,out))//1024,'KB')
        pg.close()
    b.close()
