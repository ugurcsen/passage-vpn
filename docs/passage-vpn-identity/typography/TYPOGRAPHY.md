# PassageVPN: Typography

| Role | Typeface | Notes |
|---|---|---|
| Wordmark and headlines | **Overpass**, typically weight 700–800 | The wordmark is set in Overpass ExtraBold 800, −0.03em tracking, as one word — `PassageVPN` — then converted to outlines. |
| Body and interface | **Overpass**, regular 400 and semibold 600 | A single family keeps the payload small and suits a dense admin console. Latin Extended is included. |
| Code, IPs, certificates | **Overpass Mono** 400–600 | Use for session tables, CIDR, CN names and `.ovpn` snippets. |

## License

Both typefaces are licensed under the **SIL Open Font License 1.1**: free for commercial use and free to embed. The license texts are in `OFL-Overpass.txt` and `OFL-OverpassMono.txt`.

## Loading

**Self-hosted (recommended for the dashboard).** Copy `fonts/` and `fonts.css` into your project.
- `fonts.css` declares the Overpass variable woff2 files (Latin and Latin Extended, weights 400–800) and Overpass Mono (400–600).

**Google Fonts.**
```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Overpass:wght@400..800&family=Overpass+Mono:wght@400..600&display=swap" rel="stylesheet">
```
Or from CSS:
```css
@import url('https://fonts.googleapis.com/css2?family=Overpass:wght@400..800&family=Overpass+Mono:wght@400..600&display=swap');
```

## Type scale

The scale is available as utility classes in `scale.css` (`.pv-display`, `.pv-h1`, …).

| Token | Size / line height | Weight | Tracking | Use |
|---|---|---|---|---|
| display | 56 / 64 px | 800 | −0.02em | Hero headlines, marketing |
| h1 | 40 / 48 px | 700 | −0.02em | Page titles |
| h2 | 32 / 40 px | 700 | −0.01em | Section titles |
| h3 | 24 / 32 px | 650 | 0 | Card and panel titles |
| h4 | 20 / 28 px | 600 | 0 | Subheadings |
| body-lg | 18 / 28 px | 400 | 0 | Lead paragraphs |
| body | 16 / 24 px | 400 | 0 | Default body text |
| small | 14 / 20 px | 400 | 0 | Tables, form hints |
| caption | 12 / 16 px | 600 | +0.06em, caps | Labels, badges |
| overline | 13 / 16 px | 700 | +0.12em, caps | Eyebrows above headlines |
| code | 14 / 20 px | Mono 400 | 0 | IPs, certificates, config |

## Rules

- **The wordmark** is never typed out in a font. Always use the SVG files in `logo/`.
- **All caps** are reserved for `caption` and `overline`.
- **Localized interfaces:** set the correct `lang` attribute so `text-transform: uppercase` follows language-specific casing rules.
- Overpass is a variable font in this package (weights 400–800). Intermediate weights such as 650 are available without extra files.
