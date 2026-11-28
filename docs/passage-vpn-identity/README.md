# PassageVPN: Brand Identity Package v1.0

PassageVPN is a self-hosted OpenVPN management panel (Apache License 2.0). It covers the day-to-day work of an access-server-style console — users and groups, certificates, connection profiles, access rules and live sessions — on a server you run yourself. This package contains the complete visual identity, built on **The Cut** direction selected on 28 November 2026. The three exploratory directions are archived in `directions/`.

The official identity is the only brand: the panel uses this name, palette, typography and logo without operator overrides.

## Contents

| Path | What's inside |
|---|---|
| `logo/svg/` | Full and small icons, plus the horizontal logo. Each comes in light, dark, black and white variants. The wordmark is outlined. |
| `logo/png/` | Icons at 512 and 1024 px (transparent and on background). Horizontal logo at 1200 and 2400 px wide (transparent and on background). Black and white versions. |
| `favicon/` | `favicon.ico` (16/32/48), PNG 16/32/48, `apple-touch-icon.png` (180), android-chrome 192/512, maskable 512, `favicon.svg` (adapts to light and dark), `site.webmanifest`, `head-snippet.html` |
| `color/` | `palette.md` (hex values and WCAG contrast table), `tokens.css`, `tokens.json`, `passagevpn.tailwind.preset.js` (Tailwind v3), `passagevpn.tailwind-v4.css` (Tailwind v4 `@theme`), `mui-theme.ts` (MUI light/dark palette and typography) |
| `typography/` | `TYPOGRAPHY.md` (scale and loading), `fonts.css`, `scale.css`, `fonts/` (Overpass and Overpass Mono woff2), OFL license texts |
| `GUIDELINES.md`, `guidelines.png` | Clear space, minimum sizes, color proportions, light and dark use, don'ts |
| `preview.png` | One-page overview of the package |
| `social/` | `github-social-preview.png` (1280×640, dark, default) and `github-social-preview-light.png`. Important content sits inside a 96 px safe inset. |
| `directions/` | Archive of the three Step 1 directions |
| `src/` | Build scripts. `src/build.sh` regenerates everything except `directions/`. `src/checks/` holds the 16/32/48 legibility sheet and a button-token proof. |

## Integrating into the dashboard or website

1. **Favicons.**
   - Copy these files from `favicon/` to the root of your app’s `public/` folder (for a Vite/React dashboard, typically `frontend/public/`): `.ico`, `.svg`, the PNGs, `apple-touch-icon.png` and `site.webmanifest`.
   - Paste the contents of `head-snippet.html` into the `<head>` of `index.html`.
   - The manifest paths are root-relative (`/android-chrome-192x192.png`). Adjust them if the app is served from a subpath.
2. **Colors.**
   - Import `color/tokens.css` in your global stylesheet. The dark theme activates with `[data-theme="dark"]` or follows the system preference. The product itself is dark-first; official marketing should default to Night.
   - For Tailwind v3, add `presets: [require('./passagevpn.tailwind.preset.js')]`. For v4, import `passagevpn.tailwind-v4.css` after `tokens.css`. Theme-aware classes such as `bg-primary text-on-primary`, `text-primary-text`, `text-accent-text`, `bg-success-subtle text-success` read CSS variables and follow the active theme.
   - For MUI, import `{ lightPalette, darkPalette, typography, components }` from `color/mui-theme.ts` and pass them to `createTheme`. Primary `contrastText` is Night, matching `--pv-on-primary`.
3. **Fonts.** Self-host `typography/fonts/` with `fonts.css` (preferred for privacy and performance), or use the Google Fonts link in `TYPOGRAPHY.md`.
4. **Logo.** Use the SVGs in the product:
   - `passagevpn-logo-horizontal-light.svg` on a light header or login screen
   - `passagevpn-logo-horizontal-dark.svg` in a dark sidebar
   - `passagevpn-icon-small-*.svg` for anything under 48 px
5. **GitHub.** Set `social/github-social-preview.png` as the repository social preview (Settings → General → Social preview).

## Rebuilding

```bash
cd src && ./build.sh
```

Requirements: a Python virtualenv at `.venv` in the package root (the script creates one if needed: `python3 -m venv .venv && .venv/bin/pip install fonttools brotli uharfbuzz cairosvg pillow`) and Google Chrome for the HTML previews.
