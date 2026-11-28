import { Box, useTheme } from "@mui/material";

/** Official PassageVPN wordmark. The SVG is authored, never retyped in a font. */
export function BrandLogo() {
  const { palette } = useTheme();
  const variant = palette.mode === "dark" ? "dark" : "light";

  return (
    <Box
      component="img"
      src={`/logo/passagevpn-logo-horizontal-${variant}.svg`}
      alt="PassageVPN"
      sx={{ display: "block", width: "100%", height: "auto" }}
    />
  );
}
