import { ThemeProvider } from "@mui/material";
import { render, screen } from "@testing-library/react";
import { darkTheme, lightTheme } from "@/theme";
import { BrandLogo } from "./BrandLogo";

describe("BrandLogo", () => {
  it("uses the dark wordmark on the dark theme", () => {
    render(
      <ThemeProvider theme={darkTheme}>
        <BrandLogo />
      </ThemeProvider>,
    );

    expect(screen.getByRole("img", { name: "PassageVPN" })).toHaveAttribute(
      "src",
      "/logo/passagevpn-logo-horizontal-dark.svg",
    );
  });

  it("uses the light wordmark on the light theme", () => {
    render(
      <ThemeProvider theme={lightTheme}>
        <BrandLogo />
      </ThemeProvider>,
    );

    expect(screen.getByRole("img", { name: "PassageVPN" })).toHaveAttribute(
      "src",
      "/logo/passagevpn-logo-horizontal-light.svg",
    );
  });
});
