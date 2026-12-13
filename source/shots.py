"""Screenshots + OG image. Usage: python3 shots.py [base_url]  (default serves site/ locally on :18951).
Visits ?notrack=1 first so analytics is never hit."""
import subprocess, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'preview'; OUT.mkdir(exist_ok=True)
base = sys.argv[1] if len(sys.argv) > 1 else None
srv = None
if not base:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', '18951'], cwd=ROOT / 'site', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1); base = 'http://localhost:18951/'
NOTRACK = "try{localStorage.setItem('infinitle_notrack','1')}catch(e){}"
pfx = 'live-' if 'github.io' in base or base.startswith('https') else ''
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for tag, vw, vh, mob in (('desktop', 1440, 900, False), ('mobile', 390, 844, True)):
            ctx = b.new_context(viewport={'width': vw, 'height': vh}, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob)
            ctx.add_init_script(NOTRACK)
            pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e, errs=errs: errs.append(str(e)))
            pg.on('console', lambda m, errs=errs: m.type == 'error' and errs.append(m.text))
            pg.goto(base + '?notrack=1', wait_until='networkidle'); pg.wait_for_timeout(2000)
            pg.screenshot(path=str(OUT / f'{pfx}{tag}-hero.png'))
            for path, name in (('', 'home'), ('weekly/2026-w50/', 'edition'), ('membership/', 'membership')):
                if pfx and name != 'home': continue
                pg.goto(base + path + '?notrack=1', wait_until='networkidle'); pg.wait_for_timeout(800)
                pg.evaluate("document.querySelectorAll('.rv').forEach(e=>e.classList.add('in'))"); pg.wait_for_timeout(900)
                pg.screenshot(path=str(OUT / f'{pfx}{tag}-{name}-full.png'), full_page=True)
            print(tag, 'errors:', errs)
            ctx.close()
        if not pfx:
            ctx = b.new_context(viewport={'width': 1200, 'height': 630}); ctx.add_init_script(NOTRACK)
            pg = ctx.new_page(); pg.goto(base + '?notrack=1', wait_until='networkidle')
            pg.add_style_tag(content='.site-header,.hero-cta,.hero-foot{display:none!important}.hero{min-height:630px!important}.hero .lead{max-width:30em}')
            pg.wait_for_timeout(2500)
            pg.screenshot(path=str(OUT / 'og-raw.png'))
            Image.open(OUT / 'og-raw.png').convert('RGB').save(ROOT / 'src/static/assets/img/og.jpg', 'JPEG', quality=86, optimize=True, progressive=True)
            ctx.close()
        b.close()
finally:
    if srv: srv.terminate()
print('done')
