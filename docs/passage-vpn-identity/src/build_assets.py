"""PassageVPN logo + favicon assets. Run: ../.venv/bin/python build_assets.py"""
import os, io, json, struct
import cairosvg
from PIL import Image
from icons import full, small, svg, file_uid, DESC
from text_to_path import text_path

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')) + '/'
NIGHT, ICE, TEAL, WHITE, BLACK = '#0F1520', '#E6EDF6', '#26C6A2', '#FFFFFF', '#000000'
# variant: (icon color, accent, wordmark, recommended background)
VARIANTS = {
    'light': (NIGHT, TEAL, NIGHT, '#F4F6FB'),
    'dark':  (ICE,   TEAL, ICE,   NIGHT),
    'black': (BLACK, BLACK, BLACK, WHITE),
    'white': (WHITE, WHITE, WHITE, BLACK),
}
WORDMARK = dict(
    file=ROOT + 'typography/fonts/Overpass-Variable-latin.woff2',
    axes=(('wght', 800),),
    tracking=-0.03,
)

def write(path, text):
    os.makedirs(os.path.dirname(ROOT + path), exist_ok=True)
    open(ROOT + path, 'w').write(text)

def png(svg_text, path, width=None, height=None):
    os.makedirs(os.path.dirname(ROOT + path), exist_ok=True)
    cairosvg.svg2png(bytestring=svg_text.encode(), write_to=ROOT + path,
                     output_width=width, output_height=height)

def horizontal_logo(variant, pad=0, bg=None, filename=''):
    """Icon + 'PassageVPN' wordmark (outlined). pad is in icon-heights; bg adds a background rect."""
    uid = file_uid(filename)
    fg, accent, word, _ = VARIANTS[variant]
    S = 100.0
    d, text_w, cap, _xh = text_path(WORDMARK['file'], 'PassageVPN', 100, WORDMARK['axes'], WORDMARK['tracking'])
    k = 0.46 * S / cap
    gap = 0.26 * S
    tx = S + gap
    baseline = S / 2 + 0.23 * S
    width = tx + text_w * k
    inner = '<g id="%s-icon" transform="scale(%g)">%s</g>' % (uid, S / 64, full(fg, accent))
    inner += '<path id="%s-wordmark" transform="translate(%g %g) scale(%g)" d="%s" fill="%s"/>' % (
        uid, tx, baseline, k, d, word)
    p = pad * S
    VW, VH = width + 2 * p, S + 2 * p
    bgr = ''
    if bg:
        bgr = '<rect id="%s-bg" x="%g" y="%g" width="%g" height="%g" fill="%s"/>' % (uid, -p, -p, VW, VH, bg)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%g %g %g %g" width="%g" height="%g" '
        'role="img" aria-labelledby="%s-title">'
        '<title id="%s-title">PassageVPN</title><desc id="%s-desc">%s</desc>%s%s</svg>'
        % (-p, -p, VW, VH, round(VW, 2), round(VH, 2), uid, uid, uid, DESC, bgr, inner)
    )

def icon_on_bg(inner, vb, pad_frac, bg, radius_frac=0, filename=''):
    """Center the mark on a background; pad_frac is the margin on each side as a fraction of the total."""
    uid = file_uid(filename)
    s = 1 - 2 * pad_frac
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" role="img" aria-labelledby="%s-title">'
        '<title id="%s-title">PassageVPN</title><desc id="%s-desc">%s</desc>'
        '<rect id="%s-bg" width="100" height="100" rx="%g" fill="%s"/>'
        '<g id="%s-mark" transform="translate(%g %g) scale(%g)">%s</g></svg>'
        % (uid, uid, uid, DESC, uid, radius_frac * 100, bg, uid,
           pad_frac * 100, pad_frac * 100, 100 * s / vb, inner)
    )

# ---------- logos ----------
for v, (fg, accent, word, bg) in VARIANTS.items():
    write(f'logo/svg/passagevpn-icon-{v}.svg',
          svg(full(fg, accent), uid=file_uid(f'passagevpn-icon-{v}.svg')))
    write(f'logo/svg/passagevpn-icon-small-{v}.svg',
          svg(small(fg, accent), uid=file_uid(f'passagevpn-icon-small-{v}.svg'), vb=16))
    fn = f'passagevpn-logo-horizontal-{v}.svg'
    write(f'logo/svg/{fn}', horizontal_logo(v, filename=fn))

for v in ('light', 'dark'):
    fg, accent, word, bg = VARIANTS[v]
    for size in (512, 1024):
        png(svg(full(fg, accent), uid='tmp'), f'logo/png/passagevpn-icon-{v}-{size}.png', size, size)
    png(icon_on_bg(full(fg, accent), 64, 0.16, bg, filename=f'passagevpn-icon-{v}-bg-1024.png'),
        f'logo/png/passagevpn-icon-{v}-bg-1024.png', 1024, 1024)
    for width in (1200, 2400):
        png(horizontal_logo(v, filename=f'passagevpn-logo-horizontal-{v}.svg'),
            f'logo/png/passagevpn-logo-horizontal-{v}-{width}.png', width)
    fn = f'passagevpn-logo-horizontal-{v}-bg.svg'
    on_bg = horizontal_logo(v, pad=0.5, bg=bg, filename=fn)
    write(f'logo/svg/{fn}', on_bg)
    for width in (1200, 2400):
        png(on_bg, f'logo/png/passagevpn-logo-horizontal-{v}-bg-{width}.png', width)

for v in ('black', 'white'):
    fg, accent, word, bg = VARIANTS[v]
    png(svg(full(fg, accent), uid='tmp'), f'logo/png/passagevpn-icon-{v}-1024.png', 1024, 1024)
    png(horizontal_logo(v, filename=f'passagevpn-logo-horizontal-{v}.svg'),
        f'logo/png/passagevpn-logo-horizontal-{v}-2400.png', 2400)

# ---------- favicons ----------
# Dark-first tile: Ice walls and Teal light on Night, slightly rounded like the existing app tile.
tile = svg(small(ICE, TEAL), uid=file_uid('favicon-16x16.png'), vb=16, bg=NIGHT, rx=2.5)
for size in (16, 32, 48):
    png(tile, f'favicon/favicon-{size}x{size}.png', size, size)
png(icon_on_bg(full(ICE, TEAL), 64, 0.18, NIGHT, filename='apple-touch-icon.png'),
    'favicon/apple-touch-icon.png', 180, 180)
for size in (192, 512):
    png(icon_on_bg(full(ICE, TEAL), 64, 0.14, NIGHT, radius_frac=0.2, filename=f'android-chrome-{size}x{size}.png'),
        f'favicon/android-chrome-{size}x{size}.png', size, size)
png(icon_on_bg(full(ICE, TEAL), 64, 0.25, NIGHT, filename='android-chrome-maskable-512x512.png'),
    'favicon/android-chrome-maskable-512x512.png', 512, 512)
Image.open(ROOT + 'favicon/apple-touch-icon.png').convert('RGB').save(ROOT + 'favicon/apple-touch-icon.png')

frames = [Image.open(ROOT + f'favicon/favicon-{s}x{s}.png').convert('RGBA') for s in (16, 32, 48)]
frames[2].save(ROOT + 'favicon/favicon.ico', format='ICO',
               sizes=[(16, 16), (32, 32), (48, 48)], append_images=frames[:2])

# favicon.svg: small variant, transparent, follows the system color scheme.
# IDs use the pvpn-favicon prefix so this file can be inlined next to the logo SVGs.
fg_light, fg_dark = NIGHT, ICE
mark = small('FG', 'ACCENT').replace('fill="FG"', 'class="fg"').replace('fill="ACCENT"', 'class="accent"')
favicon_svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" role="img" aria-labelledby="pvpn-favicon-title">'
    '<title id="pvpn-favicon-title">PassageVPN</title>'
    '<desc id="pvpn-favicon-desc">%s</desc>'
    '<style>'
    '.fg{fill:%s}.accent{fill:%s}'
    '@media (prefers-color-scheme:dark){.fg{fill:%s}}'
    '</style>'
    '<g id="pvpn-favicon-mark">%s</g></svg>'
) % (DESC, fg_light, TEAL, fg_dark, mark)
write('favicon/favicon.svg', favicon_svg)

write('favicon/site.webmanifest', json.dumps({
    'name': 'PassageVPN',
    'short_name': 'PassageVPN',
    'description': 'Self-hosted OpenVPN management panel: users, certificates, profiles and access rules, on a server you run yourself.',
    'icons': [
        {'src': '/android-chrome-192x192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
        {'src': '/android-chrome-512x512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
        {'src': '/android-chrome-maskable-512x512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'},
    ],
    'theme_color': '#0F1520',
    'background_color': '#0F1520',
    'display': 'standalone',
}, indent=2) + '\n')

write('favicon/head-snippet.html', '''<!-- PassageVPN favicon set: copy the files in favicon/ to the root of your site's public/ folder -->
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32x32.png" type="image/png" sizes="32x32">
<link rel="icon" href="/favicon-16x16.png" type="image/png" sizes="16x16">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#F4F6FB" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0F1520" media="(prefers-color-scheme: dark)">
''')
print('logo/ + favicon/ written')
