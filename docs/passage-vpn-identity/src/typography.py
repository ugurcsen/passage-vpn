"""Writes typography/fonts.css (local @font-face) and typography/scale.css (type scale)."""
import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')) + '/'
OUT = ROOT + 'typography/'
LATIN_EXT = 'U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF'
LATIN = 'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD'

def write_all():
    faces = []
    for fam, weight, files in [
            ("Overpass", "400 800", ("Overpass-Variable-latin-ext", "Overpass-Variable-latin")),
            ("Overpass Mono", "400 600", ("OverpassMono-Variable-latin-ext", "OverpassMono-Variable-latin"))]:
        for f, r in zip(files, (LATIN_EXT, LATIN)):
            faces.append(
                "@font-face{font-family:'%s';font-style:normal;font-weight:%s;font-display:swap;\n"
                "  src:url(fonts/%s.woff2) format('woff2');unicode-range:%s;}" % (fam, weight, f, r)
            )
    open(OUT + 'fonts.css', 'w').write(
        "/* PassageVPN local font faces: Overpass (variable, wght 400-800) and Overpass Mono (variable, wght 400-600).\n"
        "   Latin and Latin Extended subsets. License: SIL Open Font License 1.1 (see OFL-*.txt). */\n"
        + '\n'.join(faces) + '\n'
    )
    SCALE = [
        # token, family var, weight, size, line-height, tracking, extra
        ('display', 'display', 800, 56, 64, '-0.02em', ''),
        ('h1', 'display', 700, 40, 48, '-0.02em', ''),
        ('h2', 'display', 700, 32, 40, '-0.01em', ''),
        ('h3', 'sans', 650, 24, 32, '0', ''),
        ('h4', 'sans', 600, 20, 28, '0', ''),
        ('body-lg', 'sans', 400, 18, 28, '0', ''),
        ('body', 'sans', 400, 16, 24, '0', ''),
        ('small', 'sans', 400, 14, 20, '0', ''),
        ('caption', 'sans', 600, 12, 16, '0.06em', 'text-transform:uppercase;'),
        ('overline', 'display', 700, 13, 16, '0.12em', 'text-transform:uppercase;'),
        ('code', 'mono', 400, 14, 20, '0', ''),
    ]
    lines = [
        '/* PassageVPN type scale. Load fonts.css (local) or the Google Fonts link first. */',
        ':root{',
        "  --pv-font-display:'Overpass',system-ui,-apple-system,'Segoe UI',sans-serif;",
        "  --pv-font-sans:'Overpass',system-ui,-apple-system,'Segoe UI',sans-serif;",
        "  --pv-font-mono:'Overpass Mono',ui-monospace,SFMono-Regular,Menlo,monospace;",
        '}',
    ]
    for t, fam, w, sz, lh, tr, extra in SCALE:
        lines.append(
            f'.pv-{t}{{font-family:var(--pv-font-{fam});font-weight:{w};font-size:{sz}px;'
            f'line-height:{lh}px;letter-spacing:{tr};{extra}}}'
        )
    open(OUT + 'scale.css', 'w').write('\n'.join(lines) + '\n')
    print('typography/: fonts.css + scale.css written')

if __name__ == '__main__':
    write_all()
