# PassageVPN: Brand Guidelines (v1.0)

A one-page visual summary is in `guidelines.png`. An overview of the whole package is in `preview.png`.

## 1. Logo

**Concept.** A solid mass with a sharp corridor cut clean through it, and a teal light at the far end: the way through is made, not found. The mark is the product in one line — a passage you host yourself, for traffic you have allowed.

**Variants** (in `logo/svg/`):

| File | Use |
|---|---|
| `passagevpn-logo-horizontal-light.svg` | Light backgrounds. Night icon and wordmark, teal light. |
| `passagevpn-logo-horizontal-dark.svg` | Dark backgrounds. Ice icon and wordmark, teal light. |
| `passagevpn-logo-horizontal-black.svg` / `-white.svg` | Single-color reproduction, engraving, or photographic backgrounds. |
| `passagevpn-logo-horizontal-{light,dark}-bg.svg` | The logo on its own background, with built-in clear space. |
| `passagevpn-icon-*.svg` | Full icon, for 48 px and above. |
| `passagevpn-icon-small-*.svg` | Small icon on a 16×16 pixel grid, for 16–47 px. |

The wordmark is drawn in Overpass ExtraBold 800 (−0.03em) as `PassageVPN` and converted to outlines. Never retype it.

## 2. Clear space

**x = ¼ of the icon height.** In the horizontal logo, the icon height equals the logo height.

- Keep at least **x** of clear space on every side.
- The `-bg` files use 2x (half the icon height) on every side.

## 3. Minimum size

| Element | Digital | Print |
|---|---|---|
| Horizontal logo | ≥ 160 px wide (≈ 32 px tall) | ≥ 40 mm wide |
| Full icon | ≥ 48 px | ≥ 10 mm |
| Small icon | 16–47 px | 4–10 mm |

**Why a separate small icon.** The full icon’s tapered walls soften below about 48 px. The small icon simplifies the drawing:

- two heavy, axis-aligned walls
- a one-pixel inner step at the mouth of the cut
- a 2×4 px teal light
- every rectangle placed on whole pixels, so it renders crisply at 16, 32 and 48 px (1×, 2×, 3×)

## 4. Color

Full details are in `color/palette.md`.

**Proportions:**

- **60%** neutral backgrounds: Ice, white or Night
- **30%** Night and Slate, for text and structure
- **10%** Signal Blue (actions) and Teal (live / allowed)

**Contrast rules:**

- **Text on Signal Blue buttons is Night.** Night on Signal Blue is 5.68:1 (AA). White is only 3.22:1 and fails AA for normal text. This is `--pv-on-primary`.
- **If you need white text on a blue button,** use the deep fill `--pv-primary-deep` (`#2F62D4`) with `--pv-on-primary-deep`. White on that fill is 5.50:1, AA.
- **Never set body-size Signal Blue or Teal text on light backgrounds.** Use `--pv-primary-text` (`#2F62D4`, 5.50:1 on white) and `--pv-accent-text` (`#147A68`, 5.23:1 on white).
- **In the dark theme,** Signal-400 and Teal work as text on Night (6.85:1-class and above; see the palette table).

## 5. Light and dark use

- **Light backgrounds** (Ice `#F4F6FB`, white): use the `-light` variant.
- **Dark backgrounds** (Night `#0F1520`, Panel `#17202E`, Chrome `#121A29`): use the `-dark` variant.
- **Photographic or mid-tone backgrounds:** use the single-color `-black` or `-white` variant, whichever gives more contrast.
- The product is **dark-first**. Official marketing surfaces (README hero, GitHub social preview) default to Night.

## 6. Don'ts

Each of these is illustrated in `guidelines.png`.

1. Don't stretch, squash or scale the logo unevenly.
2. Don't rotate, skew or add perspective.
3. Don't change the colors. The far light stays teal, and the logo is never made entirely blue or teal.
4. Don't add shadows, glows, gradients or 3D effects.
5. Don't place the logo on busy, patterned or low-contrast backgrounds.
6. Don't retype the wordmark, whether in another typeface or in Overpass.
7. Don't replace the mark with a generic lock or shield.
8. Don't fade, outline, rearrange or redraw the logo.
