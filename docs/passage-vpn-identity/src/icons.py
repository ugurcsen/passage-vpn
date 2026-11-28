"""PassageVPN mark geometry (The Cut).

FULL icon (64x64 grid): two tapered walls with a corridor cut through them
and a teal light at the far end. Use at 48 px and above.

SMALL icon (16x16 pixel grid): two heavy walls, a one-pixel inner step at the
mouth, and a 2x4 far light. Rectangles sit on whole pixels, so the mark stays
crisp at 16/32/48 px (1x/2x/3x).
"""
DESC = 'PassageVPN mark: a corridor cut through a solid mass, with a light at the far end.'

def rect(x, y, w, h, fill):
    return '<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>' % (x, y, w, h, fill)

def poly(pts, fill):
    return '<polygon points="%s" fill="%s"/>' % (' '.join('%g,%g' % p for p in pts), fill)

def full(fg, accent):
    return ''.join([
        poly([(6, 8), (25, 14), (25, 50), (6, 56)], fg),
        poly([(39, 14), (58, 8), (58, 56), (39, 50)], fg),
        rect(29, 22, 6, 20, accent),
    ])

def small(fg, accent):
    return ''.join([
        rect(1, 1, 5, 14, fg), rect(6, 1, 1, 2, fg), rect(6, 13, 1, 2, fg),
        rect(10, 1, 5, 14, fg), rect(9, 1, 1, 2, fg), rect(9, 13, 1, 2, fg),
        rect(7, 6, 2, 4, accent),
    ])

def svg(inner, uid, vb=64, size=None, bg=None, rx=0, title='PassageVPN', desc=DESC):
    """Build an SVG whose fragment IDs are unique to `uid` (the file stem)."""
    bg_el = ''
    if bg:
        rx_attr = ' rx="%g"' % rx if rx else ''
        bg_el = '<rect id="%s-bg" width="%g" height="%g"%s fill="%s"/>' % (uid, vb, vb, rx_attr, bg)
    sz = ' width="%d" height="%d"' % (size, size) if size else ''
    desc_el = '<desc id="%s-desc">%s</desc>' % (uid, desc) if desc else ''
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %g %g"%s role="img" aria-labelledby="%s-title">'
        '<title id="%s-title">%s</title>%s%s<g id="%s-mark">%s</g></svg>'
        % (vb, vb, sz, uid, uid, title, desc_el, bg_el, uid, inner)
    )

def file_uid(filename):
    """ID prefix from a file name, e.g. logo-horizontal-light.svg -> pvpn-logo-horizontal-light."""
    stem = filename.rsplit('/', 1)[-1]
    if stem.endswith('.svg'):
        stem = stem[:-4]
    return 'pvpn-' + stem
