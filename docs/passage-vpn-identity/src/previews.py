"""Renders guidelines.png, preview.png and social/ GitHub previews from HTML with headless Chrome."""
import os, subprocess, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from palette import SIGNAL, TEAL, NEUTRAL, SEMANTIC, THEME, contrast

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')) + '/'
HTML = ROOT + 'src/html/'
LOGO = '../../logo/svg/'
FAV = '../../favicon/'
PNG = '../../logo/png/'
LT, DK = THEME['light'], THEME['dark']
NIGHT, ICE, BLUE, TEAL_500 = NEUTRAL['950'], NEUTRAL['50'], SIGNAL['500'], TEAL['500']
TAGLINE = 'Self-hosted OpenVPN management. Open source.'

BASE_CSS = f'''@import url(../../typography/fonts.css);
@font-face{{font-family:'DemoSans';src:url(../assets/SourceSans3-latin.woff2);font-weight:400 700}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:2400px;background:{ICE};color:{NIGHT};font-family:'Overpass';}}
.wide{{font-weight:800;letter-spacing:-.02em}}
.cap{{font-size:17px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:{NEUTRAL['600']}}}
.mono{{font-family:'Overpass Mono'}}
.card{{background:#fff;border-radius:18px;padding:40px;border:1px solid {NEUTRAL['200']}}}
h2{{font-weight:700;font-size:38px;margin-bottom:6px;letter-spacing:-.015em}}
p.d{{font-size:21px;line-height:1.5;color:{NEUTRAL['700']}}}
'''

def render(name, out, width=2400, height=4000):
    os.makedirs(os.path.dirname(ROOT + out) if os.path.dirname(out) else ROOT, exist_ok=True)
    subprocess.run([
        'google-chrome', '--headless=new', '--no-sandbox', '--hide-scrollbars',
        '--force-device-scale-factor=1', '--virtual-time-budget=6000',
        '--screenshot=' + ROOT + out, f'--window-size={width},{height}',
        'file://' + HTML + name,
    ], stderr=subprocess.DEVNULL, check=True)
    im = Image.open(ROOT + out).convert('RGB')
    w, h = im.size
    px = im.load()
    bg = px[3, h - 2]
    y = h - 1
    while y > 0 and all(px[x, y] == bg for x in range(0, w, 5)):
        y -= 1
    cropped = im.crop((0, 0, w, min(h, y + 48)))
    cropped.save(ROOT + out, optimize=True)
    print(out, cropped.size)
    return cropped


# ---------------- GUIDELINES ----------------
def misuse_tile(inner, label, bg='#fff'):
    return (f'<div class="mt"><div class="mi" style="background:{bg}">{inner}</div>'
            f'<div class="ml"><span>✕</span>{label}</div></div>')

H_LIGHT = f'{LOGO}passagevpn-logo-horizontal-light.svg'
H_DARK = f'{LOGO}passagevpn-logo-horizontal-dark.svg'
H_BLACK = f'{LOGO}passagevpn-logo-horizontal-black.svg'
H_WHITE = f'{LOGO}passagevpn-logo-horizontal-white.svg'
ICON = f'{LOGO}passagevpn-icon-light.svg'
ICON_SM = f'{LOGO}passagevpn-icon-small-light.svg'

LOCK = '''<svg width="56" height="56" viewBox="0 0 56 56" aria-hidden="true">
  <rect x="12" y="26" width="32" height="22" rx="3" fill="#5B6B82"/>
  <path d="M18 26 V18 A10 10 0 0 1 38 18 V26" fill="none" stroke="#5B6B82" stroke-width="5"/>
  <circle cx="28" cy="36" r="3" fill="#F4F6FB"/>
</svg>'''

misuse = ''.join([
    misuse_tile(f'<img src="{H_LIGHT}" style="height:56px;transform:scale(1.45,.7)">', 'Stretching or distorting'),
    misuse_tile(f'<img src="{H_LIGHT}" style="height:56px;transform:rotate(-12deg)">', 'Rotating or skewing'),
    misuse_tile(f'<img src="{H_LIGHT}" style="height:56px;filter:hue-rotate(80deg) saturate(1.4)">', 'Changing the colors'),
    misuse_tile(f'<img src="{H_LIGHT}" style="height:56px;filter:drop-shadow(6px 8px 4px rgba(0,0,0,.45))">', 'Adding shadows, glows or effects'),
    misuse_tile(f'<img src="{H_DARK}" style="height:56px">', 'Busy or low-contrast backgrounds',
                bg=f'repeating-linear-gradient(45deg,{SIGNAL["400"]} 0 18px,{NEUTRAL["300"]} 18px 36px,{TEAL["400"]} 36px 54px)'),
    misuse_tile(
        f'<div style="display:flex;align-items:center;gap:18px"><img src="{ICON}" style="height:56px">'
        f'<span style="font-family:Georgia,Times,serif;font-weight:700;font-style:italic;font-size:46px">PassageVPN</span></div>',
        'Retyping the wordmark in another font'),
    misuse_tile(
        f'<div style="display:flex;align-items:center;gap:14px">{LOCK}'
        f'<img src="{H_LIGHT}" style="height:56px;clip-path:inset(0 0 0 20%);margin-left:-70px"></div>',
        'Replacing the mark with a lock or shield'),
    misuse_tile(f'<img src="{H_LIGHT}" style="height:56px;opacity:.35">', 'Fading, outlining or redrawing'),
])

r = lambda a, b: f'{contrast(a, b):.2f}:1'
guidelines = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{BASE_CSS}
.wrap{{padding:64px 80px}}
.top{{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:40px}}
.top h1{{font-size:64px}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:32px;margin-bottom:32px}}
.cs{{position:relative;display:flex;justify-content:center;align-items:center;height:330px;background:{ICE};border-radius:12px;margin-top:24px}}
.cs .box{{position:relative;padding:30px;outline:2px dashed {BLUE}}}
.cs .box img{{height:110px;display:block;outline:1px solid rgba(15,21,32,.25)}}
.xm{{position:absolute;background:rgba(79,140,255,.22);display:flex;align-items:center;justify-content:center;font-family:'Overpass Mono';font-size:22px;color:{SIGNAL['700']};font-weight:500}}
.ms{{display:flex;gap:40px;align-items:flex-end;margin-top:28px}}
.ms div{{display:flex;flex-direction:column;gap:10px;font-size:18px;color:{NEUTRAL['700']}}}
.ms b{{color:{NIGHT}}}
.ratio{{display:flex;height:120px;border-radius:12px;overflow:hidden;margin-top:24px}}
.ratio div{{display:flex;align-items:flex-end;padding:14px;font-size:20px;font-weight:600}}
.ld{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:24px}}
.ld>div{{height:180px;border-radius:12px;display:flex;align-items:center;justify-content:center;position:relative}}
.ld small{{position:absolute;left:14px;bottom:10px;font-size:16px;opacity:.75}}
.mis{{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin-top:24px}}
.mi{{height:200px;border-radius:12px;display:flex;align-items:center;justify-content:center;border:1px solid {NEUTRAL['200']};overflow:hidden}}
.ml{{font-size:19px;font-weight:600;margin-top:10px;display:flex;gap:10px;align-items:center}}
.ml span{{display:inline-flex;width:28px;height:28px;border-radius:50%;background:{SEMANTIC['danger']['base']};color:#fff;align-items:center;justify-content:center;font-size:16px}}
ul.r{{font-size:20px;line-height:1.6;color:{NEUTRAL['700']};margin:14px 0 0 22px}}
</style></head><body><div class="wrap">
<div class="top"><div><div class="cap">PassageVPN · Brand guidelines · v1.0</div>
<h1 class="wide" style="margin-top:10px">Logo usage at a glance</h1></div>
<img src="{H_LIGHT}" style="height:64px" alt="PassageVPN"></div>
<div class="grid2">
 <div class="card"><h2>Clear space</h2>
  <p class="d"><b>x = ¼ of the icon height.</b> Keep at least x of empty space on all four sides of the logo. No text, edges or other logos may enter this area.</p>
  <div class="cs"><div class="box"><img src="{H_LIGHT}" alt="">
   <div class="xm" style="left:0;top:0;width:30px;height:100%">x</div>
   <div class="xm" style="right:0;top:0;width:30px;height:100%">x</div>
   <div class="xm" style="left:30px;right:30px;top:0;height:30px">x</div>
   <div class="xm" style="left:30px;right:30px;bottom:0;height:30px">x</div>
  </div></div></div>
 <div class="card"><h2>Minimum size</h2>
  <p class="d">Below these sizes the wordmark loses legibility. Under 48 px, use the <b>small icon</b>: two heavy walls and a teal light, aligned to the pixel grid.</p>
  <div class="ms">
   <div><img src="{H_LIGHT}" style="height:32px" alt=""><span><b>Horizontal logo</b><br>≥ 160 px wide · ≥ 40 mm in print</span></div>
   <div><img src="{ICON}" style="height:48px;width:48px" alt=""><span><b>Full icon</b><br>≥ 48 px · ≥ 10 mm</span></div>
   <div><div style="display:flex;gap:12px;align-items:flex-end"><img src="{ICON_SM}" style="height:32px" alt=""><img src="{ICON_SM}" style="height:16px" alt=""></div><span><b>Small icon</b><br>16–47 px (favicon)</span></div>
  </div>
  <div style="display:flex;gap:28px;align-items:center;margin-top:30px;padding-top:24px;border-top:1px solid {NEUTRAL['100']}">
   <img src="{FAV}favicon-16x16.png" style="width:128px;height:128px;image-rendering:pixelated;border-radius:8px" alt="">
   <img src="{ICON}" style="width:128px;height:128px;background:{ICE};border-radius:8px;padding:10px" alt="">
   <p class="d" style="font-size:19px"><b>Left:</b> the 16 px small icon at 8× zoom: two walls, a one-pixel inner step and a 2×4 px teal light, all on whole pixels.<br><b>Right:</b> the full icon with tapered walls, for 48 px and above.</p>
  </div></div>
</div>
<div class="grid2">
 <div class="card"><h2>Color proportions</h2>
  <p class="d">Signal Blue is for actions. Teal is for “live / allowed”. Neither is a large fill.</p>
  <div class="ratio">
   <div style="flex:60;background:{ICE};border:1px solid {NEUTRAL['200']};border-radius:12px 0 0 12px">60% Ice / White / Night</div>
   <div style="flex:30;background:{NIGHT};color:{NEUTRAL['100']}">30% Night · Slate</div>
   <div style="flex:7;background:{BLUE};color:{LT['on-primary']}">Blue</div>
   <div style="flex:3;background:{TEAL_500};color:{LT['on-accent']}">Teal</div>
  </div>
  <ul class="r">
   <li>Text on Signal Blue buttons is <b>Night</b> ({r(NIGHT, BLUE)}); white fails AA ({r('#FFFFFF', BLUE)}).</li>
   <li>For blue text on light backgrounds use <b class="mono">{SIGNAL['700']}</b> ({r(SIGNAL['700'], '#FFFFFF')} on white).</li>
   <li>For teal text on light backgrounds use <b class="mono">{TEAL['700']}</b> ({r(TEAL['700'], '#FFFFFF')} on white). Teal itself fails AA as text ({r(TEAL_500, ICE)} on Ice).</li>
  </ul></div>
 <div class="card"><h2>Light and dark backgrounds</h2>
  <p class="d">Use the Night logo on light backgrounds and the Ice logo on dark ones; the teal light stays the same on both. Black and white versions cover single-color use.</p>
  <div class="ld">
   <div style="background:{ICE};border:1px solid {NEUTRAL['200']}"><img src="{H_LIGHT}" style="height:52px" alt=""><small>passagevpn-logo-horizontal-light</small></div>
   <div style="background:{NIGHT};color:{ICE}"><img src="{H_DARK}" style="height:52px" alt=""><small>passagevpn-logo-horizontal-dark</small></div>
   <div style="background:#fff;border:1px solid {NEUTRAL['200']}"><img src="{H_BLACK}" style="height:52px" alt=""><small>single color · black</small></div>
   <div style="background:{NEUTRAL['600']};color:#fff"><img src="{H_WHITE}" style="height:52px" alt=""><small>single color · white</small></div>
  </div></div>
</div>
<div class="card"><h2>Don'ts</h2>
 <p class="d">Always use the logo files as supplied: never redraw, recolor or add effects. Do not fall back to a generic lock or shield.</p>
 <div class="mis">{misuse}</div>
</div>
</div></body></html>'''
os.makedirs(HTML, exist_ok=True)
open(HTML + 'guidelines.html', 'w').write(guidelines)


# ---------------- PREVIEW ----------------
def strip(scale, name):
    cells = ''.join(
        f'<div style="background:{v};color:{NIGHT if contrast(NIGHT, v) > contrast("#FFFFFF", v) else "#fff"}">'
        f'<b>{k}</b><span class="mono">{v}</span></div>' for k, v in scale.items())
    return f'<div class="sl">{name}</div><div class="strip">{cells}</div>'

semantic = ''.join(
    f'<div class="sem" style="background:{s["subtle"]};color:{s["text"]}">'
    f'<i style="background:{s["base"]}"></i><b>{s["name"]}</b>'
    f'<span class="mono">{s["base"]} · text {s["text"]}</span></div>'
    for s in SEMANTIC.values())

TYPE_ROWS = [
    ('display 56', "class='wide' style='font-size:56px'", 'Access under control'),
    ('h1 40', "style='font-weight:700;font-size:40px;letter-spacing:-.02em'", 'A passage you host yourself'),
    ('h2 32', "style='font-weight:700;font-size:32px'", 'Change pending approval'),
    ('h3 24', "style='font-weight:650;font-size:24px'", 'gw-01 · session history'),
    ('body 16', "style='font-size:18px;line-height:1.5'",
     'A self-hosted OpenVPN panel: users, certificates, profiles and access rules, on a server you run yourself.'),
    ('caption 12', "style='font-size:14px;font-weight:600;letter-spacing:.06em'", 'LAST CHANGE · 3 MIN AGO'),
    ('code 14', "class='mono' style='font-size:17px'", 'user@gw-01    10.8.0.14    connected'),
]
type_rows = ''.join(f'<div class="r"><small>{a}</small><span {b}>{c}</span></div>' for a, b, c in TYPE_ROWS)

def ui(theme, title, file, badge, badge_bg, badge_fg):
    t = THEME[theme]
    return f'''<div class="ui" style="background:{t['surface'] if theme=='light' else t['bg']};color:{t['text']};border:1px solid {t['border']}">
  <div class="cap" style="color:{t['muted']}">{title}</div>
  <div class="row">
    <span class="btn" style="background:{t['primary']};color:{t['on-primary']}">Allow access</span>
    <span class="btn" style="border:1.5px solid {t['border-strong']}">View sessions</span>
    <a style="color:{t['primary-text']};font-weight:650;font-size:18px;text-decoration:underline">Issue profile</a>
  </div>
  <div class="scr" style="background:{t['surface-2'] if theme=='light' else t['surface']};border:1px solid {t['border']}">
    <span>{file}</span>
    <span class="badge" style="background:{badge_bg};color:{badge_fg}">{badge}</span>
  </div>
</div>'''

preview = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{BASE_CSS}
.hero{{background:{NIGHT};color:{NEUTRAL['100']};padding:90px 80px 70px;display:flex;justify-content:space-between;align-items:flex-end}}
.hero .t{{font-size:22px;color:{NEUTRAL['400']};margin-top:26px;max-width:980px;line-height:1.5}}
.wrap{{padding:48px 80px;display:grid;grid-template-columns:repeat(12,1fr);gap:28px}}
.s5{{grid-column:span 5}}.s7{{grid-column:span 7}}.s12{{grid-column:span 12}}
.ics{{display:flex;gap:22px;margin-top:22px;align-items:flex-end;flex-wrap:wrap}}
.ics figure{{display:flex;flex-direction:column;gap:10px;align-items:center;font-size:16px;color:{NEUTRAL['600']}}}
.tab{{display:flex;gap:4px;margin-top:22px}}
.tab div{{display:flex;align-items:center;gap:10px;padding:12px 18px;border-radius:10px 10px 0 0;font-size:16px;width:300px}}
.sl{{font-size:18px;font-weight:600;margin:22px 0 10px}}
.strip{{display:grid;grid-template-columns:repeat(11,1fr);border-radius:12px;overflow:hidden}}
.strip div{{height:110px;padding:12px;display:flex;flex-direction:column;justify-content:flex-end;font-size:15px;gap:4px}}
.semg{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:22px}}
.sem{{border-radius:12px;padding:18px;display:flex;flex-direction:column;gap:6px;font-size:20px}}
.sem i{{width:36px;height:36px;border-radius:8px;margin-bottom:6px}}
.sem span{{font-size:15px}}
.ty .r{{display:flex;align-items:baseline;gap:24px;border-bottom:1px solid {NEUTRAL['100']};padding:12px 0}}
.ty .r small{{width:150px;flex:none;font-family:'Overpass Mono';font-size:15px;color:{NEUTRAL['500']}}}
.ui{{border-radius:16px;padding:32px;display:flex;flex-direction:column;gap:18px}}
.btn{{display:inline-flex;align-items:center;gap:10px;padding:14px 22px;border-radius:8px;font-weight:650;font-size:18px}}
.row{{display:flex;gap:14px;align-items:center;flex-wrap:wrap}}
.badge{{font-family:'Overpass';font-size:13px;font-weight:600;letter-spacing:.06em;padding:5px 10px;border-radius:5px}}
.scr{{border-radius:10px;padding:16px 18px;font-family:'Overpass Mono';font-size:16px;display:flex;justify-content:space-between;align-items:center}}
</style></head><body>
<div class="hero"><div>
  <img src="{H_DARK}" style="height:140px" alt="PassageVPN">
  <p class="t">{TAGLINE}<br>
  <span class="cap" style="color:{NEUTRAL['500']}">Brand identity package v1.0 · The Cut · November 28, 2026</span></p>
</div>
<div style="display:flex;gap:24px;align-items:flex-end">
  <img src="{PNG}passagevpn-icon-light-bg-1024.png" style="width:180px;border-radius:40px" alt="">
  <img src="{LOGO}passagevpn-icon-dark.svg" style="width:180px" alt="">
</div></div>
<div class="wrap">
 <div class="card s7"><div class="cap">Logo</div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:20px">
   <div style="background:{ICE};border-radius:12px;height:200px;display:flex;align-items:center;justify-content:center"><img src="{H_LIGHT}" style="height:64px" alt=""></div>
   <div style="background:{BLUE};border-radius:12px;height:200px;display:flex;align-items:center;justify-content:center"><img src="{H_BLACK}" style="height:64px" alt=""></div>
   <div style="background:#fff;border:1px solid {NEUTRAL['200']};border-radius:12px;height:200px;display:flex;align-items:center;justify-content:center"><img src="{H_BLACK}" style="height:64px" alt=""></div>
   <div style="background:{NEUTRAL['600']};border-radius:12px;height:200px;display:flex;align-items:center;justify-content:center"><img src="{H_WHITE}" style="height:64px" alt=""></div>
  </div></div>
 <div class="card s5"><div class="cap">Icon and favicon</div>
  <div class="ics">
   <figure><img src="{ICON}" style="width:150px" alt=""><span>Full icon · ≥48 px</span></figure>
   <figure><img src="{FAV}android-chrome-maskable-512x512.png" style="width:150px;border-radius:50%" alt=""><span>maskable 512</span></figure>
   <figure><img src="{FAV}favicon-48x48.png" style="width:48px" alt=""><span>48</span></figure>
   <figure><img src="{FAV}favicon-32x32.png" style="width:32px" alt=""><span>32</span></figure>
   <figure><img src="{FAV}favicon-16x16.png" style="width:16px" alt=""><span>16</span></figure>
  </div>
  <div class="tab">
   <div style="background:#DEE1E6;color:#202124"><img src="{FAV}favicon-16x16.png" width="16" alt="">PassageVPN · Users</div>
   <div style="background:#121A29;color:#E6EDF6"><img src="{FAV}favicon-16x16.png" width="16" alt="">PassageVPN · Sessions</div>
  </div>
  <p class="d" style="font-size:17px;margin-top:14px">From 16 to 47 px, a simplified small icon aligned to the pixel grid is used.</p>
 </div>
 <div class="card s12"><div class="cap">Color</div>
  {strip(SIGNAL, 'Signal Blue (primary) · 500 = ' + BLUE)}
  {strip(TEAL, 'Teal (accent / live) · 500 = ' + TEAL_500)}
  {strip(NEUTRAL, 'Neutral: Night 950 · Panel 800 · Slate 600 · Mist 400 · Ice 50')}
  <div class="semg">{semantic}</div>
 </div>
 <div class="card s7 ty"><div class="cap">Typography: Overpass · Overpass Mono (OFL)</div>{type_rows}</div>
 <div class="s5" style="display:flex;flex-direction:column;gap:20px">
  {ui('light', 'Interface · light', 'user@gw-01 · 10.8.0.14', 'PENDING APPROVAL', SEMANTIC['warning']['subtle'], SEMANTIC['warning']['text'])}
  {ui('dark', 'Interface · dark', 'user@gw-01 · connected', 'HASH ISSUED', SEMANTIC['success']['dark_subtle'], SEMANTIC['success']['dark'])}
 </div>
</div></body></html>'''
open(HTML + 'preview.html', 'w').write(preview)


# ---------------- SOCIAL (1280x640, safe inset 96 px) ----------------
def social_html(theme):
    t = THEME[theme]
    logo = H_DARK if theme == 'dark' else H_LIGHT
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1280px;height:640px;background:{t['bg']};color:{t['text']};overflow:hidden}}
.safe{{position:absolute;left:96px;top:96px;right:96px;bottom:96px;display:flex;flex-direction:column;justify-content:center}}
.mark{{display:flex;align-items:center;gap:36px}}
.mark img.logo{{height:96px}}
.mark img.icon{{width:96px;height:96px}}
.line{{height:4px;width:120px;background:{t['primary']};margin:36px 0 28px;border-radius:2px}}
.tag{{font-size:36px;line-height:1.35;font-weight:500;max-width:980px;color:{t['text']}}}
.sub{{margin-top:18px;font-size:20px;letter-spacing:.08em;text-transform:uppercase;color:{t['muted']};font-weight:700}}
</style></head><body>
<div class="safe">
  <div class="mark">
    <img class="logo" src="{logo}" alt="PassageVPN">
  </div>
  <div class="line"></div>
  <p class="tag">{TAGLINE}</p>
  <p class="sub">Apache License 2.0</p>
</div>
</body></html>'''

open(HTML + 'social-dark.html', 'w').write(social_html('dark'))
open(HTML + 'social-light.html', 'w').write(social_html('light'))


def main():
    os.makedirs(HTML, exist_ok=True)
    os.makedirs(ROOT + 'social', exist_ok=True)
    render('guidelines.html', 'guidelines.png')
    render('preview.html', 'preview.png')
    # social: exact 1280x640, do not trim
    for src, dest in (('social-dark.html', 'social/github-social-preview.png'),
                      ('social-light.html', 'social/github-social-preview-light.png')):
        subprocess.run([
            'google-chrome', '--headless=new', '--no-sandbox', '--hide-scrollbars',
            '--force-device-scale-factor=1', '--virtual-time-budget=4000',
            '--screenshot=' + ROOT + dest, '--window-size=1280,640',
            'file://' + HTML + src,
        ], stderr=subprocess.DEVNULL, check=True)
        im = Image.open(ROOT + dest).convert('RGB')
        if im.size != (1280, 640):
            im = im.resize((1280, 640), Image.LANCZOS)
            im.save(ROOT + dest)
        print(dest, im.size)


if __name__ == '__main__':
    main()
