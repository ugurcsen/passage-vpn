/* PassageVPN MUI theme, copied from docs/passage-vpn-identity/color/mui-theme.ts.
 *
 * Usage (Vite / React panel):
 *   import { createTheme, ThemeProvider, CssBaseline } from '@mui/material';
 *   import { lightPalette, darkPalette, typography, components } from '@/theme/identity';
 *
 *   const theme = createTheme({
 *     palette: mode === 'dark' ? darkPalette : lightPalette,
 *     typography,
 *     components,
 *   });
 *
 * Primary buttons use Signal Blue with Night contrast text (WCAG AA).
 * Load typography/fonts.css (or the Google Fonts link) before mounting the app.
 */
export const typography = {
  "fontFamily": "Overpass, system-ui, -apple-system, 'Segoe UI', sans-serif",
  "h1": {
    "fontSize": "2.5rem",
    "lineHeight": "3rem",
    "fontWeight": 700,
    "letterSpacing": "-0.02em"
  },
  "h2": {
    "fontSize": "2rem",
    "lineHeight": "2.5rem",
    "fontWeight": 700,
    "letterSpacing": "-0.01em"
  },
  "h3": {
    "fontSize": "1.5rem",
    "lineHeight": "2rem",
    "fontWeight": 650
  },
  "h4": {
    "fontSize": "1.25rem",
    "lineHeight": "1.75rem",
    "fontWeight": 600
  },
  "h5": {
    "fontSize": "1.125rem",
    "lineHeight": "1.75rem",
    "fontWeight": 600
  },
  "h6": {
    "fontSize": "1rem",
    "lineHeight": "1.5rem",
    "fontWeight": 600
  },
  "body1": {
    "fontSize": "1rem",
    "lineHeight": "1.5rem",
    "fontWeight": 400
  },
  "body2": {
    "fontSize": "0.875rem",
    "lineHeight": "1.25rem",
    "fontWeight": 400
  },
  "button": {
    "fontSize": "0.875rem",
    "lineHeight": "1.25rem",
    "fontWeight": 650,
    "textTransform": "none"
  },
  "caption": {
    "fontSize": "0.75rem",
    "lineHeight": "1rem",
    "fontWeight": 600,
    "letterSpacing": "0.06em"
  },
  "overline": {
    "fontSize": "0.8125rem",
    "lineHeight": "1rem",
    "fontWeight": 700,
    "letterSpacing": "0.12em"
  }
} as const;

export const lightPalette = {
  "mode": "light",
  "primary": {
    "main": "#4F8CFF",
    "dark": "#2F62D4",
    "light": "#3B7DFF",
    "contrastText": "#0F1520"
  },
  "secondary": {
    "main": "#26C6A2",
    "dark": "#147A68",
    "light": "#3DCEAB",
    "contrastText": "#0F1520"
  },
  "success": {
    "main": "#1F9D55",
    "contrastText": "#0F1520"
  },
  "warning": {
    "main": "#E8A400",
    "contrastText": "#0F1520"
  },
  "error": {
    "main": "#D1243A",
    "contrastText": "#FFFFFF"
  },
  "info": {
    "main": "#2B6BCF",
    "contrastText": "#FFFFFF"
  },
  "text": {
    "primary": "#0F1520",
    "secondary": "#5B6B82"
  },
  "divider": "#C9D4E4",
  "background": {
    "default": "#F4F6FB",
    "paper": "#FFFFFF"
  }
} as const;

export const darkPalette = {
  "mode": "dark",
  "primary": {
    "main": "#4F8CFF",
    "dark": "#3B7DFF",
    "light": "#6B9BFF",
    "contrastText": "#0F1520"
  },
  "secondary": {
    "main": "#26C6A2",
    "dark": "#147A68",
    "light": "#3DCEAB",
    "contrastText": "#0F1520"
  },
  "success": {
    "main": "#4CC985",
    "contrastText": "#0F1520"
  },
  "warning": {
    "main": "#F5C04A",
    "contrastText": "#0F1520"
  },
  "error": {
    "main": "#FF6B7D",
    "contrastText": "#0F1520"
  },
  "info": {
    "main": "#7AA5FF",
    "contrastText": "#0F1520"
  },
  "text": {
    "primary": "#E6EDF6",
    "secondary": "#8FA3BD"
  },
  "divider": "#223049",
  "background": {
    "default": "#0F1520",
    "paper": "#17202E"
  }
} as const;

export const components = {
  MuiButton: {
    styleOverrides: {
      root: { borderRadius: 8, fontWeight: 650 },
    },
    defaultProps: { disableElevation: true },
  },
  MuiCssBaseline: {
    styleOverrides: {
      body: { fontFamily: typography.fontFamily },
      'code, kbd, pre, samp': { fontFamily: "'Overpass Mono', ui-monospace, monospace" },
    },
  },
} as const;
