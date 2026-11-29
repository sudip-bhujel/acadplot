# Bundled fonts

AcadPlot registers these files with Matplotlib at import, so its font presets
render the same on every machine without a TeX installation. The files are
unmodified copies taken from TeX Live 2026; each keeps its own license, separate
from AcadPlot's MIT license.

| File | Family | Version | License | TeX Live package |
|---|---|---|---|---|
| `Inconsolatazi4-Regular.otf` | Inconsolatazi4 | 1.015 | SIL OFL 1.1 (`LICENSE-Inconsolata-OFL.txt`) | `inconsolata` |
| `Inconsolatazi4-Bold.otf` | Inconsolatazi4 | 1.015 | Apache 2.0 (`LICENSE-Apache-2.0.txt`) | `inconsolata` |
| `LibertinusSerif-{Regular,Italic,Bold}.otf` | Libertinus Serif | 7.051 | SIL OFL 1.1 (`LICENSE-Libertinus-OFL.txt`) | `libertinus-fonts` |
| `Arimo-{Regular,Italic,Bold}.ttf` | Arimo | 1.23 | Apache 2.0 (`LICENSE-Apache-2.0.txt`) | `arimo` |

Inconsolatazi4 is Michael Sharpe's derivative of Raph Levien's Inconsolata, the
same font the `zi4` LaTeX package uses. Arimo is metrically compatible with
Arial. The `times` preset uses STIXGeneral, which ships with Matplotlib.
