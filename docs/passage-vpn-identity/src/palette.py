"""PassageVPN color system: defines the palette, computes WCAG contrast ratios,
and writes color/ (palette.md, tokens.css, tokens.json, Tailwind v3/v4, MUI theme)."""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')) + '/'
OUT = ROOT + 'color/'

# Primary: Signal Blue. 500 is the brand fill; 700 is the deep fill for white text.
SIGNAL = {
    '50': '#EBF1FF', '100': '#D4E3FF', '200': '#B3CCFF', '300': '#8BB0FF', '400': '#6B9BFF',
    '500': '#4F8CFF', '600': '#3B7DFF', '700': '#2F62D4', '800': '#244CA8', '900': '#1B3A80', '950': '#121F4A',
}
# Accent: Teal. 500 is the "live / allowed" light in the mark; 700 is accent-text on light surfaces.
TEAL = {
    '50': '#E7F8F3', '100': '#C6F0E5', '200': '#8EE3CE', '300': '#54D4B6', '400': '#3DCEAB',
    '500': '#26C6A2', '600': '#1A9E86', '700': '#147A68', '800': '#0D5F52', '900': '#0A4A40', '950': '#062E28',
}
# Neutral: Night → Ice, aligned with the product's dark-first navy console.
NEUTRAL = {
    '50': '#F4F6FB', '100': '#E6EDF6', '200': '#C9D4E4', '300': '#A4B4C9', '400': '#8FA3BD',
    '500': '#6B7F99', '600': '#5B6B82', '700': '#3D4F68', '800': '#17202E', '900': '#121A29', '950': '#0F1520',
}
NAMED = {
    'Night': NEUTRAL['950'], 'Panel': NEUTRAL['800'], 'Chrome': NEUTRAL['900'],
    'Mist': NEUTRAL['400'], 'Slate': NEUTRAL['600'], 'Ice': NEUTRAL['50'],
    'Signal Blue': SIGNAL['500'], 'Teal': TEAL['500'],
}
# base: fill/icon; text: text on light surfaces (AA); subtle: light tint;
# dark / dark_subtle: dark-theme text and tint. Chosen to stay distinct from Teal and Signal Blue.
SEMANTIC = {
    'success': {'name': 'Success', 'base': '#1F9D55', 'text': '#17703E', 'subtle': '#E6F4EC',
                'dark': '#4CC985', 'dark_subtle': '#12301F', 'on_base': '#0F1520'},
    'warning': {'name': 'Warning', 'base': '#E8A400', 'text': '#8A5A00', 'subtle': '#FDF3D7',
                'dark': '#F5C04A', 'dark_subtle': '#3A2C08', 'on_base': '#0F1520'},
    'danger':  {'name': 'Danger',  'base': '#D1243A', 'text': '#B01E31', 'subtle': '#FBE7EA',
                'dark': '#FF6B7D', 'dark_subtle': '#3D1218', 'on_base': '#FFFFFF'},
    'info':    {'name': 'Info',    'base': '#2B6BCF', 'text': '#1F55C4', 'subtle': '#E8EFFD',
                'dark': '#7AA5FF', 'dark_subtle': '#14244A', 'on_base': '#FFFFFF'},
}

def _sem(theme):
    t = {}
    for k, s in SEMANTIC.items():
        t[k] = s['text'] if theme == 'light' else s['dark']
        t[k + '-subtle'] = s['subtle'] if theme == 'light' else s['dark_subtle']
        t[k + '-fill'] = s['base'] if theme == 'light' else s['dark']
        t['on-' + k] = s['on_base'] if theme == 'light' else NEUTRAL['950']
    return t

# Hover of the default (500) button must keep Night text at AA. #3B7DFF is 4.84:1.
# A separate deep fill (#2F62D4, signal-700) is provided for cases that need white text (5.50:1).
THEME = {
    'light': {
        'bg': NEUTRAL['50'], 'surface': '#FFFFFF', 'surface-2': NEUTRAL['100'],
        'border': NEUTRAL['200'], 'border-strong': NEUTRAL['300'],
        'text': NEUTRAL['950'], 'muted': NEUTRAL['600'], 'subtle': NEUTRAL['500'],
        'primary': SIGNAL['500'], 'primary-hover': SIGNAL['600'], 'primary-active': SIGNAL['700'],
        'on-primary': NEUTRAL['950'],
        'primary-deep': SIGNAL['700'], 'on-primary-deep': '#FFFFFF',
        'primary-text': SIGNAL['700'], 'primary-subtle': SIGNAL['50'], 'focus-ring': SIGNAL['500'],
        'accent': TEAL['500'], 'on-accent': NEUTRAL['950'],
        'accent-text': TEAL['700'], 'accent-subtle': TEAL['50'],
        **_sem('light'),
    },
    'dark': {
        'bg': NEUTRAL['950'], 'surface': NEUTRAL['800'], 'surface-2': NEUTRAL['900'],
        'border': '#223049', 'border-strong': NEUTRAL['700'],
        'text': NEUTRAL['100'], 'muted': NEUTRAL['400'], 'subtle': NEUTRAL['500'],
        'primary': SIGNAL['500'], 'primary-hover': SIGNAL['400'], 'primary-active': SIGNAL['600'],
        'on-primary': NEUTRAL['950'],
        'primary-deep': SIGNAL['700'], 'on-primary-deep': '#FFFFFF',
        'primary-text': SIGNAL['400'], 'primary-subtle': '#15233F', 'focus-ring': SIGNAL['400'],
        'accent': TEAL['500'], 'on-accent': NEUTRAL['950'],
        'accent-text': TEAL['400'], 'accent-subtle': '#0F2A24',
        **_sem('dark'),
    },
}

# Semantic keys that also appear as theme tokens (so Tailwind can read CSS variables).
THEME_SEMANTIC = []
for _k in SEMANTIC:
    THEME_SEMANTIC += [_k, _k + '-subtle', _k + '-fill', 'on-' + _k]


def luminance(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

def grade(r):
    if r >= 7: return 'AAA'
    if r >= 4.5: return 'AA'
    if r >= 3: return 'AA large text / UI'
    return 'FAIL'


def pairs():
    W, N, I, P = '#FFFFFF', NEUTRAL['950'], NEUTRAL['50'], NEUTRAL['800']
    out = []
    def add(fg, bg, note):
        r = contrast(fg, bg); out.append((fg, bg, r, grade(r), note))
    add(W, SIGNAL['500'], 'White text on a Signal Blue button')
    add(N, SIGNAL['500'], 'Night text on a Signal Blue button (recommended on-primary)')
    add(N, SIGNAL['600'], 'Night text on the light-theme hover (600)')
    add(N, SIGNAL['400'], 'Night text on the dark-theme hover (400)')
    add(W, SIGNAL['700'], 'White text on Signal-700 (primary-deep)')
    add(SIGNAL['500'], W, 'Signal Blue text on white')
    add(SIGNAL['500'], I, 'Signal Blue text on Ice')
    add(SIGNAL['600'], W, 'Signal-600 text on white')
    add(SIGNAL['700'], W, 'Signal-700 text (primary-text) on white')
    add(SIGNAL['700'], I, 'Signal-700 text (primary-text) on Ice')
    add(SIGNAL['400'], N, 'Signal-400 text (dark primary-text) on Night')
    add(SIGNAL['400'], P, 'Signal-400 text on Panel')
    add(SIGNAL['500'], N, 'Signal Blue text on Night')
    add(TEAL['500'], W, 'Teal text on white')
    add(TEAL['500'], I, 'Teal text on Ice')
    add(TEAL['700'], W, 'Teal-700 text (accent-text) on white')
    add(TEAL['700'], I, 'Teal-700 text (accent-text) on Ice')
    add(N, TEAL['500'], 'Night text on a Teal fill (on-accent)')
    add(W, TEAL['500'], 'White text on a Teal fill')
    add(TEAL['500'], N, 'Teal text on Night')
    add(TEAL['400'], N, 'Teal-400 text (dark accent-text) on Night')
    add(TEAL['500'], P, 'Teal text on Panel')
    add(N, I, 'Night text on Ice')
    add(N, W, 'Night text on white')
    add(NEUTRAL['100'], N, 'Ice-100 text on Night')
    add(NEUTRAL['600'], W, 'Slate (light muted) on white')
    add(NEUTRAL['600'], I, 'Slate (light muted) on Ice')
    add(NEUTRAL['400'], N, 'Mist (dark muted) on Night')
    add(NEUTRAL['400'], P, 'Mist (dark muted) on Panel')
    add(NEUTRAL['500'], W, 'Neutral-500 text on white')
    add(NEUTRAL['300'], W, 'Neutral-300 border on white (decorative)')
    add(NEUTRAL['200'], I, 'Neutral-200 border on Ice (decorative)')
    add('#223049', N, 'Dark border on Night (decorative)')
    for k, s in SEMANTIC.items():
        add(s['text'], W, f"{s['name']} text ({k}.text) on white")
        add(s['text'], s['subtle'], f"{s['name']} text on its subtle background")
        add(s['dark'], N, f"{s['name']} dark-theme text on Night")
        add(s['dark'], s['dark_subtle'], f"{s['name']} dark text on dark subtle background")
        best = W if contrast(W, s['base']) >= contrast(N, s['base']) else N
        add(best, s['base'], f"Best text color on the {s['name'].lower()} fill (base)")
    return out


def write_tokens_css():
    lines = [
        '/* PassageVPN color tokens, generated by src/palette.py.',
        '   Light theme is the default; dark theme via [data-theme="dark"] or the system preference. */',
        ':root{',
    ]
    for n, scale in (('signal', SIGNAL), ('teal', TEAL), ('neutral', NEUTRAL)):
        lines += [f'  --pv-{n}-{k}:{v};' for k, v in scale.items()]
    for k, s in SEMANTIC.items():
        for kk, vv in s.items():
            if kk == 'name':
                continue
            lines.append(f'  --pv-{k}-{kk.replace("_", "-")}:{vv};')
    lines.append('')
    lines += [f'  --pv-{k}:{v};' for k, v in THEME['light'].items()]
    lines += ['  color-scheme:light;', '}']
    dark = [f'  --pv-{k}:{v};' for k, v in THEME['dark'].items()] + ['  color-scheme:dark;']
    lines += ['[data-theme="dark"]{'] + dark + ['}']
    lines += ['@media (prefers-color-scheme:dark){', '  :root:not([data-theme="light"]){'] + ['  ' + d for d in dark] + ['  }', '}']
    open(OUT + 'tokens.css', 'w').write('\n'.join(lines) + '\n')


def write_tailwind():
    # Static scales stay as hex; every theme-aware token — including semantic colours —
    # reads a CSS variable so it follows [data-theme] / prefers-color-scheme.
    themed = {k: f'var(--pv-{k})' for k in THEME['light']}
    tw = {'signal': SIGNAL, 'teal': TEAL, 'neutral': NEUTRAL, **themed}
    js = (
        "/** PassageVPN Tailwind v3 preset.\n"
        " *  Usage in tailwind.config.js: presets: [require('./passagevpn.tailwind.preset.js')]\n"
        " *  Theme-aware colours (bg, surface, text, primary, success, ...) read CSS variables\n"
        " *  from tokens.css — import tokens.css in your global stylesheet. */\n"
        "module.exports = {\n  darkMode: ['class', '[data-theme=\"dark\"]'],\n  theme: { extend: {\n"
        f"    colors: {json.dumps(tw, indent=6)[:-1]}    }},\n"
        "    fontFamily: {\n"
        "      display: ['Overpass', 'system-ui', 'sans-serif'],\n"
        "      sans: ['Overpass', 'system-ui', 'sans-serif'],\n"
        "      mono: ['\"Overpass Mono\"', 'ui-monospace', 'monospace'],\n"
        "    },\n"
        "    borderRadius: { DEFAULT: '8px', lg: '12px' },\n"
        "  } },\n};\n"
    )
    open(OUT + 'passagevpn.tailwind.preset.js', 'w').write(js)
    v4 = [
        '/* PassageVPN for Tailwind v4: @import "tailwindcss"; @import "./tokens.css"; @import "./passagevpn.tailwind-v4.css"; */',
        '@theme {',
    ]
    v4 += [f'  --color-signal-{k}: {v};' for k, v in SIGNAL.items()]
    v4 += [f'  --color-teal-{k}: {v};' for k, v in TEAL.items()]
    v4 += [f'  --color-neutral-{k}: {v};' for k, v in NEUTRAL.items()]
    v4 += [
        "  --font-display: 'Overpass', system-ui, sans-serif;",
        "  --font-sans: 'Overpass', system-ui, sans-serif;",
        "  --font-mono: 'Overpass Mono', ui-monospace, monospace;",
        '}',
        '/* Theme-aware colours, switched by tokens.css */',
        '@theme inline {',
    ]
    v4 += [f'  --color-{k}: var(--pv-{k});' for k in THEME['light']]
    v4 += ['}']
    open(OUT + 'passagevpn.tailwind-v4.css', 'w').write('\n'.join(v4) + '\n')


def write_mui():
    """A MUI (Material UI) theme module. Colours are inlined from this palette so the file
    can be dropped into a React panel without a runtime CSS-variable lookup. Keep it in
    sync by regenerating from src/palette.py."""
    def obj(d, indent=2):
        inner = ',\n'.join(' ' * indent + json.dumps(k) + ': ' + json.dumps(v) for k, v in d.items())
        return '{\n' + inner + ',\n' + ' ' * (indent - 2) + '}'

    L, D = THEME['light'], THEME['dark']
    typography = {
        'fontFamily': "Overpass, system-ui, -apple-system, 'Segoe UI', sans-serif",
        'h1': {'fontSize': '2.5rem', 'lineHeight': '3rem', 'fontWeight': 700, 'letterSpacing': '-0.02em'},
        'h2': {'fontSize': '2rem', 'lineHeight': '2.5rem', 'fontWeight': 700, 'letterSpacing': '-0.01em'},
        'h3': {'fontSize': '1.5rem', 'lineHeight': '2rem', 'fontWeight': 650},
        'h4': {'fontSize': '1.25rem', 'lineHeight': '1.75rem', 'fontWeight': 600},
        'h5': {'fontSize': '1.125rem', 'lineHeight': '1.75rem', 'fontWeight': 600},
        'h6': {'fontSize': '1rem', 'lineHeight': '1.5rem', 'fontWeight': 600},
        'body1': {'fontSize': '1rem', 'lineHeight': '1.5rem', 'fontWeight': 400},
        'body2': {'fontSize': '0.875rem', 'lineHeight': '1.25rem', 'fontWeight': 400},
        'button': {'fontSize': '0.875rem', 'lineHeight': '1.25rem', 'fontWeight': 650, 'textTransform': 'none'},
        'caption': {'fontSize': '0.75rem', 'lineHeight': '1rem', 'fontWeight': 600, 'letterSpacing': '0.06em'},
        'overline': {'fontSize': '0.8125rem', 'lineHeight': '1rem', 'fontWeight': 700, 'letterSpacing': '0.12em'},
    }
    def palette(theme, t):
        return {
            'mode': theme,
            'primary': {'main': t['primary'], 'dark': t['primary-active'], 'light': t['primary-hover'],
                        'contrastText': t['on-primary']},
            'secondary': {'main': t['accent'], 'dark': TEAL['700'], 'light': TEAL['400'],
                          'contrastText': t['on-accent']},
            'success': {'main': t['success-fill'], 'contrastText': t['on-success']},
            'warning': {'main': t['warning-fill'], 'contrastText': t['on-warning']},
            'error':   {'main': t['danger-fill'], 'contrastText': t['on-danger']},
            'info':    {'main': t['info-fill'], 'contrastText': t['on-info']},
            'text': {'primary': t['text'], 'secondary': t['muted']},
            'divider': t['border'],
            'background': {'default': t['bg'], 'paper': t['surface']},
        }
    ts = f'''/* PassageVPN MUI theme. Generated by src/palette.py — do not edit by hand.
 *
 * Usage (Vite / React panel):
 *   import {{ createTheme, ThemeProvider, CssBaseline }} from '@mui/material';
 *   import {{ lightPalette, darkPalette, typography, components }} from './mui-theme';
 *
 *   const theme = createTheme({{
 *     palette: mode === 'dark' ? darkPalette : lightPalette,
 *     typography,
 *     components,
 *   }});
 *
 * Primary buttons use Signal Blue with Night contrast text (WCAG AA).
 * Load typography/fonts.css (or the Google Fonts link) before mounting the app.
 */
export const typography = {json.dumps(typography, indent=2)} as const;

export const lightPalette = {json.dumps(palette('light', L), indent=2)} as const;

export const darkPalette = {json.dumps(palette('dark', D), indent=2)} as const;

export const components = {{
  MuiButton: {{
    styleOverrides: {{
      root: {{ borderRadius: 8, fontWeight: 650 }},
    }},
    defaultProps: {{ disableElevation: true }},
  }},
  MuiCssBaseline: {{
    styleOverrides: {{
      body: {{ fontFamily: typography.fontFamily }},
      'code, kbd, pre, samp': {{ fontFamily: "'Overpass Mono', ui-monospace, monospace" }},
    }},
  }},
}} as const;
'''
    # "as const" after JSON is fine. typography reference in components works at runtime in TS/JS.
    open(OUT + 'mui-theme.ts', 'w').write(ts)


def write_palette_md(P):
    c = contrast
    def table(scale, name):
        return f'| Step | {name} |\n|---|---|\n' + '\n'.join(f'| {k} | `{v}` |' for k, v in scale.items())
    md = [
        '# PassageVPN: Color Palette', '',
        'Contrast ratios are computed by `src/palette.py` using the WCAG 2.x relative luminance formula. The thresholds are:',
        '- **AA, normal text:** 4.5:1',
        '- **AA, large text and UI components:** 3:1. Large text means ≥ 24 px, or ≥ 18.66 px bold.',
        '- **AAA:** 7:1', '',
        '## Core colors', '', '| Name | Hex | Role |', '|---|---|---|',
        f'| Signal Blue | `{SIGNAL["500"]}` | Primary accent: button fills, focus ring, interactive chrome |',
        f'| Teal | `{TEAL["500"]}` | Accent: the “live / allowed” light in the mark, connected status |',
        f'| Night | `{NEUTRAL["950"]}` | Text, dark background, logo, on-primary |',
        f'| Panel | `{NEUTRAL["800"]}` | Dark-theme surface |',
        f'| Chrome | `{NEUTRAL["900"]}` | Dark app bar and drawer |',
        f'| Ice | `{NEUTRAL["50"]}` | Light background |',
        f'| Slate | `{NEUTRAL["600"]}` | Muted text on light surfaces |',
        f'| Mist | `{NEUTRAL["400"]}` | Muted text on dark surfaces |', '',
        '## Usage ratio', '',
        '- **60%** neutral backgrounds: Ice, white or Night.',
        '- **30%** Night and Slate, for text and structure.',
        '- **10%** Signal Blue and Teal, for actions, emphasis and live status only.', '',
        'Never use Signal Blue or Teal as a large background fill. Teal is reserved for “allowed / connected / live”; Signal Blue is reserved for actions.', '',
        '## Scales', '', table(SIGNAL, 'Signal (blue)'), '', table(TEAL, 'Teal'), '',
        table(NEUTRAL, 'Neutral (Night to Ice)'), '',
        '## Semantic colors', '',
        'Each semantic color comes in these roles:',
        '- **base:** fills and icons on light surfaces.',
        '- **text:** text on light surfaces. Passes AA.',
        '- **subtle:** light background tint.',
        '- **dark** and **dark_subtle:** the dark-theme equivalents.',
        '- **on_base:** recommended text on the base fill.', '',
        '| Key | base | text | subtle | dark | dark_subtle | on_base |',
        '|---|---|---|---|---|---|---|',
    ]
    md += [
        f"| {k} | `{s['base']}` | `{s['text']}` | `{s['subtle']}` | `{s['dark']}` | `{s['dark_subtle']}` | `{s['on_base']}` |"
        for k, s in SEMANTIC.items()
    ]
    md += [
        '', 'Success is a true green, kept distinct from Teal. Info is a deeper royal blue, kept distinct from Signal Blue. Warning leans amber so it cannot be mistaken for either brand color.', '',
        '## Theme tokens', '', '| Token | Light | Dark |', '|---|---|---|',
    ]
    md += [f'| `--pv-{k}` | `{THEME["light"][k]}` | `{THEME["dark"][k]}` |' for k in THEME['light']]
    md += ['', '## WCAG contrast table', '', '| Foreground | Background | Ratio | Result | Note |', '|---|---|---|---|---|']
    md += [f'| `{a}` | `{b}` | {r:.2f}:1 | {g} | {n} |' for a, b, r, g, n in P]
    md += [
        '', '## Key findings and rules', '',
        '1. **Text on Signal Blue buttons is Night, not white.**',
        f'   - White on Signal Blue is {c("#FFFFFF", SIGNAL["500"]):.2f}:1. It fails AA for normal text and passes for large text only.',
        f'   - Night on Signal Blue is {c(NEUTRAL["950"], SIGNAL["500"]):.2f}:1 and passes AA, so `--pv-on-primary` is Night (`{NEUTRAL["950"]}`).',
        f'2. **The light-theme hover fill is Signal-600 `{SIGNAL["600"]}`.** Night on 600 is {c(NEUTRAL["950"], SIGNAL["600"]):.2f}:1, AA.',
        f'3. **If you need white text on a blue button,** use the deep fill `--pv-primary-deep` (`{SIGNAL["700"]}`) with `--pv-on-primary-deep` (`#FFFFFF`). White on Signal-700 is {c("#FFFFFF", SIGNAL["700"]):.2f}:1, AA.',
        '4. **Do not use Signal Blue (#4F8CFF) for text on light backgrounds.**',
        f'   - It is {c(SIGNAL["500"], "#FFFFFF"):.2f}:1 on white and {c(SIGNAL["500"], NEUTRAL["50"]):.2f}:1 on Ice.',
        f'   - For links and emphasized text, use **Signal-700 `{SIGNAL["700"]}`** (`--pv-primary-text`): {c(SIGNAL["700"], "#FFFFFF"):.2f}:1 on white and {c(SIGNAL["700"], NEUTRAL["50"]):.2f}:1 on Ice, both AA.',
        f'5. **Do not use Teal (#26C6A2) for text on light backgrounds.**',
        f'   - It is {c(TEAL["500"], "#FFFFFF"):.2f}:1 on white and {c(TEAL["500"], NEUTRAL["50"]):.2f}:1 on Ice, both a fail.',
        f'   - Use **Teal-700 `{TEAL["700"]}`** (`--pv-accent-text`): {c(TEAL["700"], "#FFFFFF"):.2f}:1 on white and {c(TEAL["700"], NEUTRAL["50"]):.2f}:1 on Ice, both AA.',
        f'   - Night on a Teal fill is {c(NEUTRAL["950"], TEAL["500"]):.2f}:1, AAA, so `--pv-on-accent` is also Night. White on Teal fails AA ({c("#FFFFFF", TEAL["500"]):.2f}:1).',
        '6. **Both brand colours work as text in the dark theme.**',
        f'   - Signal Blue on Night is {c(SIGNAL["500"], NEUTRAL["950"]):.2f}:1; Signal-400 (dark `primary-text`) is {c(SIGNAL["400"], NEUTRAL["950"]):.2f}:1.',
        f'   - Teal on Night is {c(TEAL["500"], NEUTRAL["950"]):.2f}:1.',
        '7. **Muted text uses two tokens.**',
        f'   - Light theme: Slate `{NEUTRAL["600"]}` is {c(NEUTRAL["600"], "#FFFFFF"):.2f}:1 on white and {c(NEUTRAL["600"], NEUTRAL["50"]):.2f}:1 on Ice.',
        f'   - Dark theme: Mist `{NEUTRAL["400"]}` is {c(NEUTRAL["400"], NEUTRAL["950"]):.2f}:1 on Night and {c(NEUTRAL["400"], NEUTRAL["800"]):.2f}:1 on Panel.',
        f'   - Mist on Ice is only {c(NEUTRAL["400"], NEUTRAL["50"]):.2f}:1 — never use it for text on light surfaces.',
        '8. **Borders are decorative and stay below 3:1.** For interactive boundaries such as form fields, use `--pv-border-strong` or the focus ring.',
        '',
    ]
    open(OUT + 'palette.md', 'w').write('\n'.join(md))


def write_all():
    os.makedirs(OUT, exist_ok=True)
    P = pairs()
    tokens = {
        'color': {
            'signal': SIGNAL, 'teal': TEAL, 'neutral': NEUTRAL, 'named': NAMED,
            'semantic': {k: {kk: vv for kk, vv in v.items() if kk != 'name'} for k, v in SEMANTIC.items()},
        },
        'theme': THEME,
    }
    json.dump(tokens, open(OUT + 'tokens.json', 'w'), indent=2)
    write_tokens_css()
    write_tailwind()
    write_mui()
    write_palette_md(P)
    fails = sum(1 for p in P if p[3] == 'FAIL')
    print(f'color/: {len(P)} contrast pairs, {fails} documented failures (decorative or disallowed combinations)')
    return P


if __name__ == '__main__':
    write_all()
