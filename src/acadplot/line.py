from typing import List, Optional, Tuple

from .draw import draw, parse_xy_series, start_plot
from .styles import apply_axis_style, apply_grid
from .utils import save, styled_legend


def plot_line(
    lines: List[Tuple],
    location: Optional[str] = "best",
    fig_size: Optional[Tuple[float, float]] = None,
    label: Optional[Tuple[str, str]] = None,
    ax=None,
    xticks: Optional[List[float] | range] = None,
    yticks: Optional[List[float] | range] = None,
    xstart: Optional[float] = None,
    ystart: Optional[float] = None,
    font_size: Optional[float] = None,
    label_size: Optional[float] = None,
    tick_size: Optional[float] = None,
    legend_size: Optional[float] = None,
    ncols: int = 1,
    columnspacing: float = 0.5,
    grid: Optional[str] = None,
    fname: Optional[str] = None,
    legend_outside: bool | str = False,
):
    """Plot multiple lines with markers and a legend.

    Args:
        lines (List[Tuple]): Lines to plot, each (x, y, label),
            (x, y, marker, label), or (x, y, color, marker, label). Omit color
            to use the active theme palette; omit marker to cycle through
            distinct filled markers.
        location (str, optional): Legend location, or None for no legend. Defaults to "best".
        fig_size (Tuple[float, float], optional): Figure size. Defaults to the active style.
        label (Tuple[str, str], optional): Labels for the x and y axes. Defaults to None (no axis labels).
        ax (Optional[plt.Axes], optional): Axes to plot on. Creates new if None. Defaults to None.
        xticks (Optional[List[float] | range], optional): Custom x-axis ticks. Defaults to None.
        yticks (Optional[List[float] | range], optional): Custom y-axis ticks. Defaults to None.
        xstart (Optional[float], optional): Minimum x-axis value. Defaults to None.
        ystart (Optional[float], optional): Minimum y-axis value. Defaults to None.
        font_size (float, optional): Base font size for labels, ticks, and legend. Defaults to the active style.
        label_size (float, optional): Axis label size. Defaults to font_size or the active style.
        tick_size (float, optional): Tick label size. Defaults to font_size or the active style.
        legend_size (float, optional): Legend text size. Defaults to font_size or the active style.
        ncols (int, optional): Number of columns in the legend. Defaults to 1.
        columnspacing (float, optional): Spacing between legend columns. Defaults to 0.5.
        grid (str, optional): Grid preset: "major-y", "major", "major-minor", or "none".
        fname (Optional[str], optional): Filename to save the plot. Defaults to None (not saved).
    """
    fig, ax, style, tick_size, legend_size = start_plot(
        ax, fig_size, label, font_size, label_size, tick_size, legend_size
    )
    apply_grid(ax, grid or str(style["line_grid"]))

    for idx, line in enumerate(lines):
        draw(ax, *parse_xy_series(line, idx))

    styled_legend(
        ax,
        location,
        legend_size=legend_size,
        ncols=ncols,
        columnspacing=columnspacing,
        legend_outside=legend_outside,
    )

    if xticks is not None:
        ax.set_xticks(xticks)
    if yticks is not None:
        ax.set_yticks(yticks)

    ax.tick_params(axis="both", labelsize=tick_size)
    apply_axis_style(ax)

    if xstart is not None:
        ax.set_xlim(left=xstart)
    if ystart is not None:
        ax.set_ylim(bottom=ystart)

    if fname:
        save(fig, fname, close=False)

    return fig, ax
