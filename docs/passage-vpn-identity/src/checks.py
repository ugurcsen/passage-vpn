"""Quality checks for the PassageVPN identity package:

- favicon.ico frames match the source PNGs
- 8x zoom sheet of the 16/32/48 favicons (and favicon.svg in light and dark)
- every SVG id in logo/ and favicon/ is unique across the package (safe to inline together)
- on-primary / on-accent button tokens actually pass AA
"""
import io, os, re, struct, sys, cairosvg
from PIL import Image, ImageChops, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from palette import THEME, contrast, grade, SIGNAL, TEAL, NEUTRAL

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')) + '/'
CHECK = ROOT + 'src/checks/'
os.makedirs(CHECK, exist_ok=True)


def check_ico():
    data = open(ROOT + 'favicon/favicon.ico', 'rb').read()
    _, kind, count = struct.unpack('<HHH', data[:6])
    print(f'favicon.ico: type={kind} frames={count}')
    assert kind == 1 and count == 3
    for i in range(count):
        w, h, _, _, _, bpp, size, offset = struct.unpack('<BBBBHHII', data[6 + 16 * i:22 + 16 * i])
        blob = data[offset:offset + size]
        frame = Image.open(io.BytesIO(blob)).convert('RGBA')
        source = Image.open(ROOT + f'favicon/favicon-{w}x{w}.png').convert('RGBA')
        same = ImageChops.difference(frame, source).getbbox() is None
        fmt = 'PNG' if blob[:4] == b'\x89PNG' else 'BMP'
        print(f'  {w}x{h} {bpp}bpp {fmt} identical to favicon-{w}x{w}.png: {same}')
        assert same


def write_zoom_sheet():
    ZOOM = 8
    X0 = 16 * 8 + 32 * 8 + 48 * 8 + 4 * 40
    sheet = Image.new('RGB', (X0 + 330, 48 * ZOOM + 2 * 40 + 120), '#9a9a9a')
    x = 40
    for s in (16, 32, 48):
        im = Image.open(ROOT + f'favicon/favicon-{s}x{s}.png').convert('RGBA')
        big = im.resize((s * ZOOM, s * ZOOM), Image.NEAREST)
        sheet.paste(big, (x, 40), big)
        for j, tab in enumerate(('#FFFFFF', '#DEE1E6', '#202124')):
            t = Image.new('RGB', (s + 16, s + 16), tab)
            t.paste(im, (8, 8), im)
            sheet.paste(t, (x + j * (s + 24), 48 * ZOOM + 70))
        x += s * ZOOM + 40
    for j, (scheme, tab) in enumerate((('light', '#FFFFFF'), ('dark', '#202124'))):
        s = open(ROOT + 'favicon/favicon.svg').read()
        if scheme == 'dark':
            s = s.replace('.fg{fill:#0F1520}', '.fg{fill:#E6EDF6}')
        im = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode(), output_width=16, output_height=16))).convert('RGBA')
        t = Image.new('RGB', (16, 16), tab)
        t.paste(im, (0, 0), im)
        sheet.paste(t.resize((128, 128), Image.NEAREST), (X0 + j * 150, 40))
    sheet.save(CHECK + 'favicon-8x-check.png')
    print('src/checks/favicon-8x-check.png written')


def check_svg_ids():
    """Every id in logo/svg and favicon/*.svg must be unique across those files."""
    files = []
    for folder in (ROOT + 'logo/svg', ROOT + 'favicon'):
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if name.endswith('.svg'):
                files.append(os.path.join(folder, name))
    found = {}  # id -> [files]
    id_re = re.compile(r'\bid="([^"]+)"')
    for path in files:
        text = open(path).read()
        rel = os.path.relpath(path, ROOT)
        ids = id_re.findall(text)
        # also unique within the file
        if len(ids) != len(set(ids)):
            dup = [i for i in set(ids) if ids.count(i) > 1]
            raise SystemExit(f'duplicate ids inside {rel}: {dup}')
        for i in ids:
            found.setdefault(i, []).append(rel)
    clashes = {i: fs for i, fs in found.items() if len(fs) > 1}
    if clashes:
        for i, fs in clashes.items():
            print('CLASH', i, fs)
        raise SystemExit(f'SVG id clashes: {len(clashes)} (ids must stay unique when inlined together)')
    print(f'SVG ids: {len(found)} unique ids across {len(files)} files, no clashes')
    # convention check: titles follow pvpn-<stem>-title (favicon.svg uses pvpn-favicon-title)
    for path in files:
        rel = os.path.relpath(path, ROOT)
        text = open(path).read()
        titles = re.findall(r'<title id="([^"]+)">', text)
        if not titles:
            raise SystemExit(f'no <title id> in {rel}')
        for t in titles:
            if not t.startswith('pvpn-') or not t.endswith('-title'):
                raise SystemExit(f'unexpected title id {t} in {rel}')


def write_button_proof():
    """Large token-accurate buttons, sampled so preview mocks can be checked against the same tokens."""
    from PIL import ImageFont
    pairs = [
        ('primary / light', THEME['light']['primary'], THEME['light']['on-primary'], 'Allow access'),
        ('primary hover / light', THEME['light']['primary-hover'], THEME['light']['on-primary'], 'Allow access'),
        ('primary-deep / white text', THEME['light']['primary-deep'], THEME['light']['on-primary-deep'], 'Allow access'),
        ('accent / light', THEME['light']['accent'], THEME['light']['on-accent'], 'Connected'),
        ('primary / dark', THEME['dark']['primary'], THEME['dark']['on-primary'], 'Allow access'),
    ]
    W, H, pad = 1400, 160 * len(pairs) + 40, 40
    im = Image.new('RGB', (W, H), '#6a6a70')
    draw = ImageDraw.Draw(im)
    report = []
    for i, (label, bg, fg, text) in enumerate(pairs):
        y = 20 + i * 160
        draw.rectangle([pad, y, W - pad, y + 140], fill='#3a3a40')
        # button
        bx, by, bw, bh = pad + 24, y + 36, 420, 72
        draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=12, fill=bg)
        def hex3(rgb):
            return '#%02X%02X%02X' % rgb[:3]
        def parse(h):
            h=h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
        fill = im.getpixel((bx + 20, by + 20))[:3]
        # stamp a known fg patch to sample (font rasterization antialiases)
        draw.rectangle([bx + 16, by + 16, bx + 36, by + 36], fill=fg)
        ink = im.getpixel((bx + 24, by + 24))[:3]
        if fill != parse(bg) or ink != parse(fg):
            raise SystemExit(f'pixel mismatch for {label}: fill {hex3(fill)} vs {bg}, ink {hex3(ink)} vs {fg}')
        r = contrast(fg, bg)
        g = grade(r)
        ok = r >= 4.5
        report.append((label, fg, bg, r, g, ok))
        draw.text((bx + 48, by + 18), text, fill=fg)
        draw.text((bx + 450, y + 30), f'{label}', fill='#eee')
        draw.text((bx + 450, y + 60), f'text {fg}  on  {bg}   {r:.2f}:1  {g}', fill='#cfcfcf')
        if not ok:
            raise SystemExit(f'button token failed AA: {label} {r:.2f}:1')
    im.save(CHECK + 'button-tokens.png')
    for row in report:
        print(f'  button {row[0]}: {row[3]:.2f}:1 {row[4]}  {row[1]} on {row[2]}')
    print('src/checks/button-tokens.png written')
    return report


def sample_preview_buttons():
    """Walk preview.png for Signal Blue / Teal fills and confirm adjacent on-primary ink is Night."""
    path = ROOT + 'preview.png'
    if not os.path.exists(path):
        print('preview.png not yet built; skip pixel sample')
        return
    im = Image.open(path).convert('RGB')
    target = tuple(int(SIGNAL['500'][i:i+2], 16) for i in (1, 3, 5))
    night = tuple(int(NEUTRAL['950'][i:i+2], 16) for i in (1, 3, 5))
    w, h = im.size
    px = im.load()
    # Find runs of primary fill, then search inside for Night text pixels.
    hits = 0
    night_hits = 0
    seen_blocks = []
    x = 0
    while x < w:
        y = 0
        while y < h:
            if px[x, y] == target:
                # flood a small window
                hits += 1
                found_night = False
                for dy in range(-2, 80):
                    for dx in range(-2, 200):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < w and 0 <= yy < h and px[xx, yy] == night:
                            found_night = True
                            break
                    if found_night:
                        break
                if found_night:
                    night_hits += 1
                seen_blocks.append((x, y, found_night))
                # skip this block horizontally
                x2 = x
                while x2 < w and px[x2, y] == target:
                    x2 += 1
                x = x2
                continue
            y += 4
        x += 4
    print(f'preview.png: found {len(seen_blocks)} Signal Blue fill samples, {night_hits} with Night text nearby')
    if seen_blocks and night_hits == 0:
        raise SystemExit('preview.png Signal Blue buttons do not show Night text')


def main():
    os.makedirs(CHECK, exist_ok=True)
    check_ico()
    write_zoom_sheet()
    check_svg_ids()
    write_button_proof()
    sample_preview_buttons()
    print('checks passed')


if __name__ == '__main__':
    main()
