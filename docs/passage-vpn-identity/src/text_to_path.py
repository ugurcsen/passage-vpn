"""Convert a text string to SVG path data using a (variable) font, shaped with HarfBuzz."""
import io, functools, os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

@functools.lru_cache(None)
def load(path, axes):
    font = TTFont(path)
    if 'fvar' in font and axes:
        font = instancer.instantiateVariableFont(font, dict(axes))
    font.flavor = None
    buf = io.BytesIO(); font.save(buf); data = buf.getvalue()
    return TTFont(io.BytesIO(data)), hb.Font(hb.Face(data))

def text_path(path, text, size, axes=(), tracking=0.0):
    """Return (path_d, advance_width, cap_height, x_height) in px. Baseline at y=0; tracking in em."""
    font, hb_font = load(os.path.abspath(path), tuple(sorted(axes)))
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(hb_font, buf, {"kern": True, "liga": False})
    glyphs = font.getGlyphSet(); order = font.getGlyphOrder(); scale = size / font['head'].unitsPerEm
    pen = SVGPathPen(glyphs); x = 0; n = len(buf.glyph_infos)
    for i, (info, pos) in enumerate(zip(buf.glyph_infos, buf.glyph_positions)):
        tp = TransformPen(pen, (scale, 0, 0, -scale, x + pos.x_offset * scale, -pos.y_offset * scale))
        glyphs[order[info.codepoint]].draw(tp)
        x += pos.x_advance * scale + (tracking * size if i < n - 1 else 0)
    cap = getattr(font['OS/2'], 'sCapHeight', 700) * scale
    xh = getattr(font['OS/2'], 'sxHeight', 500) * scale
    return pen.getCommands(), x, cap, xh
