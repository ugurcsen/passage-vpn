# PassageVPN: Color Palette

Contrast ratios are computed by `src/palette.py` using the WCAG 2.x relative luminance formula. The thresholds are:
- **AA, normal text:** 4.5:1
- **AA, large text and UI components:** 3:1. Large text means ≥ 24 px, or ≥ 18.66 px bold.
- **AAA:** 7:1

## Core colors

| Name | Hex | Role |
|---|---|---|
| Signal Blue | `#4F8CFF` | Primary accent: button fills, focus ring, interactive chrome |
| Teal | `#26C6A2` | Accent: the “live / allowed” light in the mark, connected status |
| Night | `#0F1520` | Text, dark background, logo, on-primary |
| Panel | `#17202E` | Dark-theme surface |
| Chrome | `#121A29` | Dark app bar and drawer |
| Ice | `#F4F6FB` | Light background |
| Slate | `#5B6B82` | Muted text on light surfaces |
| Mist | `#8FA3BD` | Muted text on dark surfaces |

## Usage ratio

- **60%** neutral backgrounds: Ice, white or Night.
- **30%** Night and Slate, for text and structure.
- **10%** Signal Blue and Teal, for actions, emphasis and live status only.

Never use Signal Blue or Teal as a large background fill. Teal is reserved for “allowed / connected / live”; Signal Blue is reserved for actions.

## Scales

| Step | Signal (blue) |
|---|---|
| 50 | `#EBF1FF` |
| 100 | `#D4E3FF` |
| 200 | `#B3CCFF` |
| 300 | `#8BB0FF` |
| 400 | `#6B9BFF` |
| 500 | `#4F8CFF` |
| 600 | `#3B7DFF` |
| 700 | `#2F62D4` |
| 800 | `#244CA8` |
| 900 | `#1B3A80` |
| 950 | `#121F4A` |

| Step | Teal |
|---|---|
| 50 | `#E7F8F3` |
| 100 | `#C6F0E5` |
| 200 | `#8EE3CE` |
| 300 | `#54D4B6` |
| 400 | `#3DCEAB` |
| 500 | `#26C6A2` |
| 600 | `#1A9E86` |
| 700 | `#147A68` |
| 800 | `#0D5F52` |
| 900 | `#0A4A40` |
| 950 | `#062E28` |

| Step | Neutral (Night to Ice) |
|---|---|
| 50 | `#F4F6FB` |
| 100 | `#E6EDF6` |
| 200 | `#C9D4E4` |
| 300 | `#A4B4C9` |
| 400 | `#8FA3BD` |
| 500 | `#6B7F99` |
| 600 | `#5B6B82` |
| 700 | `#3D4F68` |
| 800 | `#17202E` |
| 900 | `#121A29` |
| 950 | `#0F1520` |

## Semantic colors

Each semantic color comes in these roles:
- **base:** fills and icons on light surfaces.
- **text:** text on light surfaces. Passes AA.
- **subtle:** light background tint.
- **dark** and **dark_subtle:** the dark-theme equivalents.
- **on_base:** recommended text on the base fill.

| Key | base | text | subtle | dark | dark_subtle | on_base |
|---|---|---|---|---|---|---|
| success | `#1F9D55` | `#17703E` | `#E6F4EC` | `#4CC985` | `#12301F` | `#0F1520` |
| warning | `#E8A400` | `#8A5A00` | `#FDF3D7` | `#F5C04A` | `#3A2C08` | `#0F1520` |
| danger | `#D1243A` | `#B01E31` | `#FBE7EA` | `#FF6B7D` | `#3D1218` | `#FFFFFF` |
| info | `#2B6BCF` | `#1F55C4` | `#E8EFFD` | `#7AA5FF` | `#14244A` | `#FFFFFF` |

Success is a true green, kept distinct from Teal. Info is a deeper royal blue, kept distinct from Signal Blue. Warning leans amber so it cannot be mistaken for either brand color.

## Theme tokens

| Token | Light | Dark |
|---|---|---|
| `--pv-bg` | `#F4F6FB` | `#0F1520` |
| `--pv-surface` | `#FFFFFF` | `#17202E` |
| `--pv-surface-2` | `#E6EDF6` | `#121A29` |
| `--pv-border` | `#C9D4E4` | `#223049` |
| `--pv-border-strong` | `#A4B4C9` | `#3D4F68` |
| `--pv-text` | `#0F1520` | `#E6EDF6` |
| `--pv-muted` | `#5B6B82` | `#8FA3BD` |
| `--pv-subtle` | `#6B7F99` | `#6B7F99` |
| `--pv-primary` | `#4F8CFF` | `#4F8CFF` |
| `--pv-primary-hover` | `#3B7DFF` | `#6B9BFF` |
| `--pv-primary-active` | `#2F62D4` | `#3B7DFF` |
| `--pv-on-primary` | `#0F1520` | `#0F1520` |
| `--pv-primary-deep` | `#2F62D4` | `#2F62D4` |
| `--pv-on-primary-deep` | `#FFFFFF` | `#FFFFFF` |
| `--pv-primary-text` | `#2F62D4` | `#6B9BFF` |
| `--pv-primary-subtle` | `#EBF1FF` | `#15233F` |
| `--pv-focus-ring` | `#4F8CFF` | `#6B9BFF` |
| `--pv-accent` | `#26C6A2` | `#26C6A2` |
| `--pv-on-accent` | `#0F1520` | `#0F1520` |
| `--pv-accent-text` | `#147A68` | `#3DCEAB` |
| `--pv-accent-subtle` | `#E7F8F3` | `#0F2A24` |
| `--pv-success` | `#17703E` | `#4CC985` |
| `--pv-success-subtle` | `#E6F4EC` | `#12301F` |
| `--pv-success-fill` | `#1F9D55` | `#4CC985` |
| `--pv-on-success` | `#0F1520` | `#0F1520` |
| `--pv-warning` | `#8A5A00` | `#F5C04A` |
| `--pv-warning-subtle` | `#FDF3D7` | `#3A2C08` |
| `--pv-warning-fill` | `#E8A400` | `#F5C04A` |
| `--pv-on-warning` | `#0F1520` | `#0F1520` |
| `--pv-danger` | `#B01E31` | `#FF6B7D` |
| `--pv-danger-subtle` | `#FBE7EA` | `#3D1218` |
| `--pv-danger-fill` | `#D1243A` | `#FF6B7D` |
| `--pv-on-danger` | `#FFFFFF` | `#0F1520` |
| `--pv-info` | `#1F55C4` | `#7AA5FF` |
| `--pv-info-subtle` | `#E8EFFD` | `#14244A` |
| `--pv-info-fill` | `#2B6BCF` | `#7AA5FF` |
| `--pv-on-info` | `#FFFFFF` | `#0F1520` |

## WCAG contrast table

| Foreground | Background | Ratio | Result | Note |
|---|---|---|---|---|
| `#FFFFFF` | `#4F8CFF` | 3.22:1 | AA large text / UI | White text on a Signal Blue button |
| `#0F1520` | `#4F8CFF` | 5.68:1 | AA | Night text on a Signal Blue button (recommended on-primary) |
| `#0F1520` | `#3B7DFF` | 4.84:1 | AA | Night text on the light-theme hover (600) |
| `#0F1520` | `#6B9BFF` | 6.76:1 | AA | Night text on the dark-theme hover (400) |
| `#FFFFFF` | `#2F62D4` | 5.50:1 | AA | White text on Signal-700 (primary-deep) |
| `#4F8CFF` | `#FFFFFF` | 3.22:1 | AA large text / UI | Signal Blue text on white |
| `#4F8CFF` | `#F4F6FB` | 2.98:1 | FAIL | Signal Blue text on Ice |
| `#3B7DFF` | `#FFFFFF` | 3.77:1 | AA large text / UI | Signal-600 text on white |
| `#2F62D4` | `#FFFFFF` | 5.50:1 | AA | Signal-700 text (primary-text) on white |
| `#2F62D4` | `#F4F6FB` | 5.09:1 | AA | Signal-700 text (primary-text) on Ice |
| `#6B9BFF` | `#0F1520` | 6.76:1 | AA | Signal-400 text (dark primary-text) on Night |
| `#6B9BFF` | `#17202E` | 6.05:1 | AA | Signal-400 text on Panel |
| `#4F8CFF` | `#0F1520` | 5.68:1 | AA | Signal Blue text on Night |
| `#26C6A2` | `#FFFFFF` | 2.17:1 | FAIL | Teal text on white |
| `#26C6A2` | `#F4F6FB` | 2.01:1 | FAIL | Teal text on Ice |
| `#147A68` | `#FFFFFF` | 5.23:1 | AA | Teal-700 text (accent-text) on white |
| `#147A68` | `#F4F6FB` | 4.84:1 | AA | Teal-700 text (accent-text) on Ice |
| `#0F1520` | `#26C6A2` | 8.43:1 | AAA | Night text on a Teal fill (on-accent) |
| `#FFFFFF` | `#26C6A2` | 2.17:1 | FAIL | White text on a Teal fill |
| `#26C6A2` | `#0F1520` | 8.43:1 | AAA | Teal text on Night |
| `#3DCEAB` | `#0F1520` | 9.24:1 | AAA | Teal-400 text (dark accent-text) on Night |
| `#26C6A2` | `#17202E` | 7.55:1 | AAA | Teal text on Panel |
| `#0F1520` | `#F4F6FB` | 16.91:1 | AAA | Night text on Ice |
| `#0F1520` | `#FFFFFF` | 18.29:1 | AAA | Night text on white |
| `#E6EDF6` | `#0F1520` | 15.51:1 | AAA | Ice-100 text on Night |
| `#5B6B82` | `#FFFFFF` | 5.43:1 | AA | Slate (light muted) on white |
| `#5B6B82` | `#F4F6FB` | 5.02:1 | AA | Slate (light muted) on Ice |
| `#8FA3BD` | `#0F1520` | 7.09:1 | AAA | Mist (dark muted) on Night |
| `#8FA3BD` | `#17202E` | 6.35:1 | AA | Mist (dark muted) on Panel |
| `#6B7F99` | `#FFFFFF` | 4.10:1 | AA large text / UI | Neutral-500 text on white |
| `#A4B4C9` | `#FFFFFF` | 2.11:1 | FAIL | Neutral-300 border on white (decorative) |
| `#C9D4E4` | `#F4F6FB` | 1.39:1 | FAIL | Neutral-200 border on Ice (decorative) |
| `#223049` | `#0F1520` | 1.38:1 | FAIL | Dark border on Night (decorative) |
| `#17703E` | `#FFFFFF` | 6.13:1 | AA | Success text (success.text) on white |
| `#17703E` | `#E6F4EC` | 5.41:1 | AA | Success text on its subtle background |
| `#4CC985` | `#0F1520` | 8.71:1 | AAA | Success dark-theme text on Night |
| `#4CC985` | `#12301F` | 6.81:1 | AA | Success dark text on dark subtle background |
| `#0F1520` | `#1F9D55` | 5.24:1 | AA | Best text color on the success fill (base) |
| `#8A5A00` | `#FFFFFF` | 5.93:1 | AA | Warning text (warning.text) on white |
| `#8A5A00` | `#FDF3D7` | 5.36:1 | AA | Warning text on its subtle background |
| `#F5C04A` | `#0F1520` | 10.90:1 | AAA | Warning dark-theme text on Night |
| `#F5C04A` | `#3A2C08` | 8.11:1 | AAA | Warning dark text on dark subtle background |
| `#0F1520` | `#E8A400` | 8.48:1 | AAA | Best text color on the warning fill (base) |
| `#B01E31` | `#FFFFFF` | 6.83:1 | AA | Danger text (danger.text) on white |
| `#B01E31` | `#FBE7EA` | 5.76:1 | AA | Danger text on its subtle background |
| `#FF6B7D` | `#0F1520` | 6.66:1 | AA | Danger dark-theme text on Night |
| `#FF6B7D` | `#3D1218` | 5.89:1 | AA | Danger dark text on dark subtle background |
| `#FFFFFF` | `#D1243A` | 5.22:1 | AA | Best text color on the danger fill (base) |
| `#1F55C4` | `#FFFFFF` | 6.66:1 | AA | Info text (info.text) on white |
| `#1F55C4` | `#E8EFFD` | 5.77:1 | AA | Info text on its subtle background |
| `#7AA5FF` | `#0F1520` | 7.54:1 | AAA | Info dark-theme text on Night |
| `#7AA5FF` | `#14244A` | 6.27:1 | AA | Info dark text on dark subtle background |
| `#FFFFFF` | `#2B6BCF` | 5.11:1 | AA | Best text color on the info fill (base) |

## Key findings and rules

1. **Text on Signal Blue buttons is Night, not white.**
   - White on Signal Blue is 3.22:1. It fails AA for normal text and passes for large text only.
   - Night on Signal Blue is 5.68:1 and passes AA, so `--pv-on-primary` is Night (`#0F1520`).
2. **The light-theme hover fill is Signal-600 `#3B7DFF`.** Night on 600 is 4.84:1, AA.
3. **If you need white text on a blue button,** use the deep fill `--pv-primary-deep` (`#2F62D4`) with `--pv-on-primary-deep` (`#FFFFFF`). White on Signal-700 is 5.50:1, AA.
4. **Do not use Signal Blue (#4F8CFF) for text on light backgrounds.**
   - It is 3.22:1 on white and 2.98:1 on Ice.
   - For links and emphasized text, use **Signal-700 `#2F62D4`** (`--pv-primary-text`): 5.50:1 on white and 5.09:1 on Ice, both AA.
5. **Do not use Teal (#26C6A2) for text on light backgrounds.**
   - It is 2.17:1 on white and 2.01:1 on Ice, both a fail.
   - Use **Teal-700 `#147A68`** (`--pv-accent-text`): 5.23:1 on white and 4.84:1 on Ice, both AA.
   - Night on a Teal fill is 8.43:1, AAA, so `--pv-on-accent` is also Night. White on Teal fails AA (2.17:1).
6. **Both brand colours work as text in the dark theme.**
   - Signal Blue on Night is 5.68:1; Signal-400 (dark `primary-text`) is 6.76:1.
   - Teal on Night is 8.43:1.
7. **Muted text uses two tokens.**
   - Light theme: Slate `#5B6B82` is 5.43:1 on white and 5.02:1 on Ice.
   - Dark theme: Mist `#8FA3BD` is 7.09:1 on Night and 6.35:1 on Panel.
   - Mist on Ice is only 2.39:1 — never use it for text on light surfaces.
8. **Borders are decorative and stay below 3:1.** For interactive boundaries such as form fields, use `--pv-border-strong` or the focus ring.
