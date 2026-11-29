from itertools import cycle
from typing import List, Optional, Sequence, Tuple

import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba
from matplotlib.patches import Patch

from .draw import (
    MARKER_FILL_ALPHA,
    fill_color_marker,
    marker_edge_color,
    parse_xy_series,
    resolve_color_key,
    resolve_marker_key,
    series_defaults,
    start_plot,
)
from .styles import apply_axis_style, apply_grid
from .utils import new_alpha, save, styled_legend


def _parse_errorbar_series(series, index: int):
    if len(series) == 6:
        x, y, yerr, color_key, marker_key, label = series
    elif len(series) == 5:
        x, y, yerr, marker_key, label = series
        color_key = None
    elif len(series) == 4:
        x, y, yerr, label = series
        color_key = marker_key = None
    else:
        raise ValueError(
            "Errorbar entries must be (x, y, yerr, label), (x, y, yerr, marker, label), "
            "or (x, y, yerr, color, marker, label)."
        )
    color_key, marker_key = fill_color_marker(label, color_key, marker_key, index)
    return x, y, yerr, color_key, marker_key, label


def _parse_box_group(group):
    if len(group) == 3:
        values, color_key, label = group
    elif len(group) == 2:
        values, label = group
        color_key = None
    else:
        raise ValueError("Box groups must be (values, color, label) or (values, label).")
    return values, series_defaults(label, color_key)[0], label


def plot_scatter(
    series: List[Tuple],
    location: Optional[str] = "best",
    fig_size: Optional[Tuple[float, float]] = None,
    label: Optional[Tuple[str, str]] = None,
    ax=None,
    font_size: Optional[float] = None,
    label_size: Optional[float] = None,
    tick_size: Optional[float] = None,
    legend_size: Optional[float] = None,
    marker_size: Optional[float] = None,
    ncols: int = 1,
    columnspacing: float = 0.5,
    grid: Optional[str] = None,
    fname: Optional[str] = None,
    legend_outside: bool | str = False,
):
    """Plot scatter series, each (x, y, label), (x, y, marker, label), or (x, y, color, marker, label).

    Pass ``location=None`` for no legend.
    """
    fig, ax, style, tick_size, legend_size = start_plot(
        ax, fig_size, label, font_size, label_size, tick_size, legend_size
    )
    apply_grid(ax, grid or str(style["line_grid"]))
    if marker_size is None:
        marker_size = 28.0 * float(style["marker_scale"])

    palette_iter = cycle(style["palette"])
    for idx, item in enumerate(series):
        x, y, color_key, marker_key, series_label = parse_xy_series(item, idx)
        color = resolve_color_key(color_key)
        if color is None:
            color = next(palette_iter)
        marker, _ = resolve_marker_key(marker_key)
        ax.scatter(
            x,
            y,
            s=marker_size,
            marker=marker,
            facecolors=new_alpha(to_rgba(color), MARKER_FILL_ALPHA),
            edgecolors=[marker_edge_color(color)],
            linewidths=float(style["marker_edge_width"]),
            label=series_label,
            zorder=3,
        )

    styled_legend(
        ax,
        location,
        legend_size=legend_size,
        ncols=ncols,
        columnspacing=columnspacing,
        legend_outside=legend_outside,
    )
    ax.tick_params(axis="both", labelsize=tick_size)
    apply_axis_style(ax)

    if fname:
        save(fig, fname, close=False)
    return fig, ax


def plot_errorbar(
    series: List[Tuple],
    location: Optional[str] = "best",
    fig_size: Optional[Tuple[float, float]] = None,
    label: Optional[Tuple[str, str]] = None,
    ax=None,
    font_size: Optional[float] = None,
    label_size: Optional[float] = None,
    tick_size: Optional[float] = None,
    legend_size: Optional[float] = None,
    capsize: float = 2.5,
    ncols: int = 1,
    columnspacing: float = 0.5,
    grid: Optional[str] = None,
    fname: Optional[str] = None,
    legend_outside: bool | str = False,
):
    """Plot line series with error bars, each (x, y, yerr, label),
    (x, y, yerr, marker, label), or (x, y, yerr, color, marker, label).

    Pass ``location=None`` for no legend.
    """
    fig, ax, style, tick_size, legend_size = start_plot(
        ax, fig_size, label, font_size, label_size, tick_size, legend_size
    )
    apply_grid(ax, grid or str(style["line_grid"]))

    for idx, item in enumerate(series):
        x, y, yerr, color_key, marker_key, series_label = _parse_errorbar_series(
            item, idx
        )
        color = resolve_color_key(color_key)
        color_kwargs = {"color": color, "ecolor": color} if color is not None else {}
        marker, marker_size = resolve_marker_key(marker_key)
        (line, _, _) = ax.errorbar(
            x,
            y,
            yerr=yerr,
            marker=marker,
            markersize=marker_size * float(style["marker_scale"]),
            markeredgewidth=float(style["marker_edge_width"]),
            linewidth=float(style["line_width"]),
            elinewidth=float(style["line_width"]) * 0.8,
            capsize=capsize,
            label=series_label,
            zorder=3,
            **color_kwargs,
        )
        resolved_color = line.get_color()
        line.set_markerfacecolor(new_alpha(to_rgba(resolved_color), MARKER_FILL_ALPHA))
        line.set_markeredgecolor(marker_edge_color(resolved_color))

    styled_legend(
        ax,
        location,
        legend_size=legend_size,
        ncols=ncols,
        columnspacing=columnspacing,
        legend_outside=legend_outside,
    )
    ax.tick_params(axis="both", labelsize=tick_size)
    apply_axis_style(ax)

    if fname:
        save(fig, fname, close=False)
    return fig, ax


def plot_box(
    groups: List[Tuple],
    fig_size: Optional[Tuple[float, float]] = None,
    label: Optional[Tuple[str, str]] = None,
    ax=None,
    font_size: Optional[float] = None,
    label_size: Optional[float] = None,
    tick_size: Optional[float] = None,
    legend_size: Optional[float] = None,
    location: Optional[str] = None,
    grid: Optional[str] = None,
    fname: Optional[str] = None,
    legend_outside: bool | str = False,
):
    """Plot grouped distributions as a box plot.

    No legend by default, since tick labels already name each group; pass
    ``location`` or ``legend_outside`` to add one.
    """
    fig, ax, style, tick_size, legend_size = start_plot(
        ax, fig_size, label, font_size, label_size, tick_size, legend_size
    )
    apply_grid(ax, grid or "major-y")

    values = []
    labels = []
    colors = []
    palette_iter = cycle(style["palette"])
    for group in groups:
        group_values, color_key, group_label = _parse_box_group(group)
        values.append(group_values)
        labels.append(group_label)
        color = resolve_color_key(color_key)
        colors.append(color if color is not None else next(palette_iter))

    box = ax.boxplot(
        values,
        tick_labels=labels,
        patch_artist=True,
        widths=0.55,
        medianprops=dict(color=str(style["axis_color"])),
    )
    for patch, color in zip(box["boxes"], colors):
        patch.set_facecolor(new_alpha(to_rgba(color), 0.28))
        patch.set_edgecolor(color)
        patch.set_linewidth(float(style["line_width"]))
    for key in ("whiskers", "caps", "medians"):
        for artist in box[key]:
            artist.set_linewidth(float(style["line_width"]))
            artist.set_color(str(style["axis_color"]))

    styled_legend(
        ax,
        location,
        legend_size=legend_size,
        legend_outside=legend_outside,
        handles=[
            Patch(facecolor=new_alpha(to_rgba(c), 0.28), edgecolor=c) for c in colors
        ],
        labels=labels,
    )

    ax.tick_params(axis="both", labelsize=tick_size)
    apply_axis_style(ax)

    if fname:
        save(fig, fname, close=False)
    return fig, ax


def plot_heatmap(
    matrix: Sequence[Sequence[float]],
    fig_size: Optional[Tuple[float, float]] = None,
    label: Optional[Tuple[str, str]] = None,
    ax=None,
    xticklabels: Optional[Sequence[str]] = None,
    yticklabels: Optional[Sequence[str]] = None,
    cmap: str = "PuBuGn",
    colorbar_label: Optional[str] = None,
    annotate: bool = False,
    fmt: str = ".2g",
    font_size: Optional[float] = None,
    label_size: Optional[float] = None,
    tick_size: Optional[float] = None,
    legend_size: Optional[float] = None,
    fname: Optional[str] = None,
):
    """Plot a matrix heatmap with optional annotations and colorbar."""
    fig, ax, style, tick_size, legend_size = start_plot(
        ax, fig_size, label, font_size, label_size, tick_size, legend_size
    )
    image = ax.imshow(matrix, cmap=cmap, aspect="auto", zorder=2)

    if xticklabels is not None:
        ax.set_xticks(range(len(xticklabels)))
        ax.set_xticklabels(xticklabels, fontsize=tick_size)
    if yticklabels is not None:
        ax.set_yticks(range(len(yticklabels)))
        ax.set_yticklabels(yticklabels, fontsize=tick_size)

    if annotate:
        colormap = plt.get_cmap(cmap)
        for row_idx, row in enumerate(matrix):
            for col_idx, value in enumerate(row):
                cell_color = colormap(image.norm(value))
                luminance = (
                    0.299 * cell_color[0]
                    + 0.587 * cell_color[1]
                    + 0.114 * cell_color[2]
                )
                annotation_color = (
                    "#F5F5F5" if luminance < 0.45 else str(style["text_color"])
                )
                ax.text(
                    col_idx,
                    row_idx,
                    format(value, fmt),
                    ha="center",
                    va="center",
                    fontsize=tick_size,
                    color=annotation_color,
                )

    colorbar = fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)
    colorbar.ax.tick_params(labelsize=tick_size, colors=str(style["tick_color"]))
    if colorbar_label is not None:
        colorbar.set_label(
            colorbar_label,
            fontsize=legend_size,
            color=str(style["axis_label_color"]),
        )

    ax.tick_params(axis="both", labelsize=tick_size)
    apply_axis_style(ax)

    if fname:
        save(fig, fname, close=False)
    return fig, ax
