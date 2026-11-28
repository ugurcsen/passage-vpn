import { createTheme, type Theme } from "@mui/material/styles";
import type {} from "@mui/x-data-grid/themeAugmentation";
import { components, darkPalette, lightPalette, typography } from "@/theme/identity";

/** Dark theme (default). Palette and type scale come from the PassageVPN identity package. */
export const darkTheme = createTheme({
  palette: darkPalette,
  typography,
  shape: { borderRadius: 8 },
  components: {
    ...components,
    MuiPaper: {
      styleOverrides: { root: { backgroundImage: "none" } },
    },
    MuiAppBar: {
      styleOverrides: { root: { backgroundColor: "#121A29" } },
    },
    MuiDrawer: {
      styleOverrides: { paper: { backgroundColor: "#121A29", borderRight: "1px solid #223049" } },
    },
    MuiDataGrid: {
      styleOverrides: {
        root: { border: "1px solid #223049" },
        // Cells default to a block layout whose line-height centering only
        // works for single-line text; chips and icon buttons then sit flush
        // against the top. Flex centers every cell content consistently.
        cell: { display: "flex", alignItems: "center" },
        columnHeader: {
          backgroundColor: "#17202E",
          // Hidden sort/column-menu icons otherwise inflate the grid's scroll
          // width and show a useless horizontal scrollbar on every data grid.
          overflow: "hidden",
        },
      },
    },
  },
});

/** Light theme. */
export const lightTheme = createTheme({
  palette: lightPalette,
  typography,
  shape: { borderRadius: 8 },
  components: {
    ...components,
    MuiDataGrid: {
      styleOverrides: {
        root: { border: "1px solid #C9D4E4" },
        // Same vertical-centering fix as the dark theme.
        cell: { display: "flex", alignItems: "center" },
        columnHeader: {
          // Hidden sort/column-menu icons otherwise inflate the grid's scroll
          // width and show a useless horizontal scrollbar on every data grid.
          overflow: "hidden",
        },
      },
    },
  },
});

/** Returns the fixed PassageVPN theme for the selected mode. */
export function buildTheme(darkMode: boolean): Theme {
  return darkMode ? darkTheme : lightTheme;
}
