from typing import List, Optional, Sequence, Tuple

from .draw import draw_bar, resolve_pattern_key, series_defaults, start_plot
from .styles import apply_axis_style, apply_grid
from .utils import save, styled_legend


def _apply_bar_axis_style(ax, tick_size: float) -> None:
    ax.tick_params(axis="both", labelsize=tick_size)
    apply_axis_style(ax)
    ax.tick_params(axis="x", length=0)


def _parse_bar(bar):
    if len(bar) == 5:
        x, y, color_key, pattern_key, label = bar
    elif len(bar) == 4:
        x, y, color_key, label = bar
        pattern_key = None
    elif len(bar) == 3:
        x, y, label = bar
        color_key = pattern_key = None
    else:
        raise ValueError("Bar entries must be (x, y, color, label) or (x, y, label).")
    return x, y, series_defaults(label, color_key)[0], pattern_key, label


def _parse_series(series):
    if len(series) == 4:
        values, color_key, pattern_key, label = series
    elif len(series) == 3:
        values, color_key, label = series
        pattern_key = None
    elif len(series) == 2:
        values, label = series
        color_key = pattern_key = None
    else:
        raise ValueError(
            "Series entries must be (values, label), (values, color, label), "
            "or (values, color, pattern, label)."
        )
    return values, series_defaults(label, color_key)[0], pattern_key, label


def _resolve_pattern(patterns, index: int, label: str, explicit_pattern):
    """Tuple pattern, else the per-call ``patterns``, else ``series_styles``."""
    pattern = explicit_pattern
    if pattern is None and patterns:
        if isinstance(patterns, dict):
            pattern = patterns.get(label)
        else:
            pattern = patterns[index % len(patterns)]
    if pattern is None:
        pattern = series_defaults(label)[2]
    return resolve_pattern_key(pattern)


def plot_bar(
    bars: List[Tuple],
    location: Optional[str] = "best",
    fig_size: Optional[Tuple[float, float]] = None,
    label: Optional[Tuple[str, str]] = None,
    ax=None,
    xticklabels: Optional[List[str]] = None,
    rotation: float = 0.0,
    font_size: Optional[float] = None,
    label_size: Optional[float] = None,
    tick_size: Optional[float] = None,
    legend_size: Optional[float] = None,
    ncols: int = 1,
    columnspacing: float = 0.5,
    bar_width: float = 0.35,
    patterns: Optional[Sequence[str | int] | dict[str, str | int]] = None,
    grid: Optional[str] = None,
    fname: Optional[str] = None,
    legend_outside: bool | str = False,
):
    """Plot a bar chart with a legend.

    Args:
        bars (List[Tuple]): List of bars, each defined by x positions, y values,
            optional color name/index/raw Matplotlib color, and label. Omit color
            to use the active theme palette cycle. Series that share x positions
            are drawn side by side, centered on each position.
        location (str, optional): Legend location, or None for no legend. Defaults to "best".
        fig_size (Tuple[float, float], optional): Figure size. Defaults to the active style.
        label (Tuple[str, str], optional): Labels for the x and y axes. Defaults to None (no axis labels).
        ax (Optional[plt.Axes], optional): Axes to plot on. Creates new if None. Defaults to None.
        xticklabels (Optional[List[str]], optional): Labels for x-axis ticks. Defaults to None.
        rotation (float, optional): Rotation angle for x-tick labels. Defaults to 0.0.
        font_size (float, optional): Base font size for labels, ticks, and legend. Defaults to the active style.
        label_size (float, optional): Axis label size. Defaults to font_size or the active style.
        tick_size (float, optional): Tick label size. Defaults to font_size or the active style.
        legend_size (float, optional): Legend text size. Defaults to font_size or the active style.
        ncols (int, optional): Number of columns in the legend. Defaults to 1.
        columnspacing (float, optional): Spacing between legend columns. Defaults to 0.5.
        bar_width (float, optional): Width of the bars. Defaults to 0.35.
        grid (str, optional): Grid preset: "major-y", "major", "major-minor", or "none".
        fname (Optional[str], optional): Filename to save the plot. Defaults to None (not saved).
    """
    fig, ax, style, tick_size, legend_size = start_plot(
        ax, fig_size, label, font_size, label_size, tick_size, legend_size
    )
    apply_grid(ax, grid or str(style["bar_grid"]))

    all_x = [pos for bar in bars for pos in bar[0]]
    dodge = len(all_x) != len(set(all_x))
    for bar_idx, bar in enumerate(bars):
        x, y, color_key, pattern_key, bar_label = _parse_bar(bar)
        if dodge:
            offset = (bar_idx - len(bars) / 2 + 0.5) * bar_width
            x = [pos + offset for pos in x]
        pattern = _resolve_pattern(patterns, bar_idx, bar_label, pattern_key)
        draw_bar(ax, x, y, color_key, bar_label, bar_width, pattern)

    styled_legend(
        ax,
        location,
        legend_size=legend_size,
        ncols=ncols,
        columnspacing=columnspacing,
        legend_outside=legend_outside,
    )

    if xticklabels is not None and bars:
        ax.set_xticks(bars[0][0])
        ax.set_xticklabels(xticklabels, rotation=rotation, fontsize=tick_size)

    _apply_bar_axis_style(ax, tick_size)

    if fname:
        save(fig, fname, close=False)

    return fig, ax


def plot_grouped_bar(
    categories: List[str],
    series: List[Tuple],
    location: Optional[str] = "best",
    fig_size: Optional[Tuple[float, float]] = None,
    label: Optional[Tuple[str, str]] = None,
    ax=None,
    rotation: float = 0.0,
    font_size: Optional[float] = None,
    label_size: Optional[float] = None,
    tick_size: Optional[float] = None,
    legend_size: Optional[float] = None,
    ncols: int = 1,
    columnspacing: float = 0.5,
    bar_width: float = 0.25,
    patterns: Optional[Sequence[str | int] | dict[str, str | int]] = None,
    grid: Optional[str] = None,
    fname: Optional[str] = None,
    legend_outside: bool | str = False,
):
    """Plot a grouped bar chart: one bar per series inside each category.

    Args:
        categories (List[str]): Category labels for the x-axis.
        series (List[Tuple]): One entry per bar in each group: (values, label),
            (values, color, label), or (values, color, pattern, label), with one
            value per category. Omit color to use the active theme palette cycle.
        location (str, optional): Legend location, or None for no legend. Defaults to "best".
        fig_size (Tuple[float, float], optional): Figure size. Defaults to the active style.
        label (Tuple[str, str], optional): Labels for the x and y axes. Defaults to None (no axis labels).
        ax (Optional[plt.Axes], optional): Axes to plot on. Creates new if None. Defaults to None.
        rotation (float, optional): Rotation angle for x-tick labels. Defaults to 0.0.
        font_size (float, optional): Base font size for labels, ticks, and legend. Defaults to the active style.
        label_size (float, optional): Axis label size. Defaults to font_size or the active style.
        tick_size (float, optional): Tick label size. Defaults to font_size or the active style.
        legend_size (float, optional): Legend text size. Defaults to font_size or the active style.
        ncols (int, optional): Number of columns in the legend. Defaults to 1.
        columnspacing (float, optional): Spacing between legend columns. Defaults to 0.5.
        bar_width (float, optional): Width of each bar. Defaults to 0.25.
        grid (str, optional): Grid preset: "major-y", "major", "major-minor", or "none".
        fname (Optional[str], optional): Filename to save the plot. Defaults to None (not saved).
    """
    if isinstance(series, str):
        raise TypeError(
            "plot_grouped_bar takes (categories, series, location); pass series "
            "as [(values, label), ...] with one value per category."
        )
    fig, ax, style, tick_size, legend_size = start_plot(
        ax, fig_size, label, font_size, label_size, tick_size, legend_size
    )
    apply_grid(ax, grid or str(style["bar_grid"]))

    group_positions = range(len(categories))
    for idx, entry in enumerate(series):
        values, color_key, pattern_key, bar_label = _parse_series(entry)
        offset = (idx - len(series) / 2 + 0.5) * bar_width
        positions = [pos + offset for pos in group_positions]
        pattern = _resolve_pattern(patterns, idx, bar_label, pattern_key)
        draw_bar(ax, positions, values, color_key, bar_label, bar_width, pattern)

    ax.set_xticks(list(group_positions))
    ax.set_xticklabels(categories, rotation=rotation, fontsize=tick_size)

    styled_legend(
        ax,
        location,
        legend_size=legend_size,
        ncols=ncols,
        columnspacing=columnspacing,
        legend_outside=legend_outside,
    )
    _apply_bar_axis_style(ax, tick_size)

    if fname:
        save(fig, fname, close=False)

    return fig, ax


def plot_stacked_bar(
    categories: List[str],
    stacks: List[Tuple],
    location: Optional[str] = "best",
    fig_size: Optional[Tuple[float, float]] = None,
    label: Optional[Tuple[str, str]] = None,
    ax=None,
    rotation: float = 0.0,
    font_size: Optional[float] = None,
    label_size: Optional[float] = None,
    tick_size: Optional[float] = None,
    legend_size: Optional[float] = None,
    ncols: int = 1,
    columnspacing: float = 0.5,
    bar_width: float = 0.35,
    patterns: Optional[Sequence[str | int] | dict[str, str | int]] = None,
    grid: Optional[str] = None,
    fname: Optional[str] = None,
    legend_outside: bool | str = False,
):
    """Plot a stacked bar chart.

    Args:
        categories (List[str]): Category labels for the x-axis.
        stacks (List[Tuple]): One entry per stack layer: (values, label),
            (values, color, label), or (values, color, pattern, label), with one
            value per category. Omit color to use the active theme palette cycle.
        location (str, optional): Legend location, or None for no legend. Defaults to "best".
        fig_size (Tuple[float, float], optional): Figure size. Defaults to the active style.
        label (Tuple[str, str], optional): Labels for the x and y axes. Defaults to None (no axis labels).
        ax (Optional[plt.Axes], optional): Axes to plot on. Creates new if None. Defaults to None.
        rotation (float, optional): Rotation angle for x-tick labels. Defaults to 0.0.
        font_size (float, optional): Base font size for labels, ticks, and legend. Defaults to the active style.
        label_size (float, optional): Axis label size. Defaults to font_size or the active style.
        tick_size (float, optional): Tick label size. Defaults to font_size or the active style.
        legend_size (float, optional): Legend text size. Defaults to font_size or the active style.
        ncols (int, optional): Number of columns in the legend. Defaults to 1.
        columnspacing (float, optional): Spacing between legend columns. Defaults to 0.5.
        bar_width (float, optional): Width of the bars. Defaults to 0.35.
        grid (str, optional): Grid preset: "major-y", "major", "major-minor", or "none".
        fname (Optional[str], optional): Filename to save the plot. Defaults to None (not saved).
    """
    fig, ax, style, tick_size, legend_size = start_plot(
        ax, fig_size, label, font_size, label_size, tick_size, legend_size
    )
    apply_grid(ax, grid or str(style["bar_grid"]))

    x_positions = range(len(categories))
    bottoms = [0.0] * len(categories)
    for idx, stack in enumerate(stacks):
        values, color_key, pattern_key, stack_label = _parse_series(stack)
        pattern = _resolve_pattern(patterns, idx, stack_label, pattern_key)
        draw_bar(
            ax,
            x_positions,
            values,
            color_key,
            stack_label,
            bar_width,
            pattern,
            bottom=bottoms,
        )
        bottoms = [bottom + value for bottom, value in zip(bottoms, values)]

    ax.set_xticks(list(x_positions))
    ax.set_xticklabels(categories, rotation=rotation, fontsize=tick_size)

    styled_legend(
        ax,
        location,
        legend_size=legend_size,
        ncols=ncols,
        columnspacing=columnspacing,
        legend_outside=legend_outside,
    )
    _apply_bar_axis_style(ax, tick_size)

    if fname:
        save(fig, fname, close=False)

    return fig, ax
