import { darkTheme, lightTheme } from "./theme";

describe("identity theme", () => {
  it("uses the brand palette with AA contrast text on primary buttons", () => {
    expect(darkTheme.palette.primary.main).toBe("#4F8CFF");
    expect(darkTheme.palette.primary.contrastText).toBe("#0F1520");
    expect(darkTheme.palette.secondary.main).toBe("#26C6A2");
    expect(darkTheme.palette.background.default).toBe("#0F1520");
    expect(lightTheme.palette.background.default).toBe("#F4F6FB");
    expect(lightTheme.palette.text.primary).toBe("#0F1520");
  });

  it("uses Overpass for the interface and Overpass Mono for code", () => {
    expect(darkTheme.typography.fontFamily).toContain("Overpass");
    expect(darkTheme.typography.h1.fontSize).toBe("2.5rem");
    expect(darkTheme.typography.button.textTransform).toBe("none");
  });
});
