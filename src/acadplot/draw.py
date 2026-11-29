from typing import List

import matplotlib.pyplot as plt
from matplotlib.colors import is_color_like, to_rgb, to_rgba

from .styles import get_current_style
from .utils import colors, markers, new_alpha, patterns

# Marker fill opacity; outlines are a darker shade of the series color, so
# markers and legend keys stay crisp.
MARKER_FILL_ALPHA = 0.85


def marker_edge_color(color) -> tuple[float, float, float]:
    """Return the marker outline color: ``color`` darkened by about 30%."""
    return tuple(channel * 0.72 for channel in to_rgb(color))

# Distinct filled shapes, cycled for series that omit a marker.
_CYCLE_MARKERS = (
    "circle",
    "square",
    "triangle_up",
    "diamond",
    "triangle_down",
    "pentagon",
    "star",
    "x_filled",
)


def resolve_color_key(color_key: str | int | None) -> str | None:
    """Resolve an AcadPlot color key, raw Matplotlib color, or default cycle color."""
    if color_key is None:
        return None
    if isinstance(color_key, int):
        return list(colors.values())[color_key]
    if color_key in colors:
        return colors[color_key]
    if is_color_like(color_key):
        return color_key
    raise ValueError(
        f"Unknown color {color_key!r}. Use a theme color name, index, or Matplotlib color."
    )


def resolve_pattern_key(pattern_key: str | int | None) -> str | None:
    """Resolve an AcadPlot pattern preset, index, raw hatch string, or no hatch."""
    if pattern_key is None:
        return None
    if isinstance(pattern_key, int):
        return list(patterns.values())[pattern_key]
    if pattern_key in patterns:
        return patterns[pattern_key]
    return pattern_key


def resolve_marker_key(marker_key: str | int) -> tuple[str, float]:
    """Resolve an AcadPlot marker name or index to (Matplotlib marker, size)."""
    if isinstance(marker_key, int):
        return list(markers.values())[marker_key]
    return markers[marker_key]


def cycle_marker(index: int) -> str:
    """Return the default marker name for the series at ``index``."""
    return _CYCLE_MARKERS[index % len(_CYCLE_MARKERS)]


def series_defaults(label, color_key=None, marker_key=None, pattern_key=None):
    """Fill omitted color, marker, and pattern from ``series_styles`` for ``label``."""
    entry = get_current_style()["series_styles"].get(label, {})
    return (
        entry.get("color") if color_key is None else color_key,
        entry.get("marker") if marker_key is None else marker_key,
        entry.get("pattern") if pattern_key is None else pattern_key,
    )


def fill_color_marker(label, color_key, marker_key, index: int):
    """Explicit value, else ``series_styles``, else palette (None) and marker cycle."""
    color_key, marker_key, _ = series_defaults(label, color_key, marker_key)
    return color_key, cycle_marker(index) if marker_key is None else marker_key


def parse_xy_series(series, index: int):
    """Normalize (x, y, [color], [marker], label) to (x, y, color, marker, label)."""
    if len(series) == 5:
        x, y, color_key, marker_key, label = series
    elif len(series) == 4:
        x, y, marker_key, label = series
        color_key = None
    elif len(series) == 3:
        x, y, label = series
        color_key = marker_key = None
    else:
        raise ValueError(
            "Series entries must be (x, y, label), (x, y, marker, label), "
            "or (x, y, color, marker, label)."
        )
    color_key, marker_key = fill_color_marker(label, color_key, marker_key, index)
    return x, y, color_key, marker_key, label


def resolve_text_sizes(style, font_size, label_size, tick_size, legend_size):
    """Return (label, tick, legend) sizes: explicit size, else font_size, else style."""
    sizes = []
    for size, key in (
        (label_size, "label_size"),
        (tick_size, "tick_size"),
        (legend_size, "legend_size"),
    ):
        if size is None:
            size = float(style[key]) if font_size is None else font_size
        sizes.append(size)
    return tuple(sizes)


def start_plot(ax, fig_size, label, font_size, label_size, tick_size, legend_size):
    """Create or reuse axes and apply the setup shared by every plot helper.

    Returns (fig, ax, style, tick_size, legend_size).
    """
    style = get_current_style()
    label_size, tick_size, legend_size = resolve_text_sizes(
        style, font_size, label_size, tick_size, legend_size
    )
    if ax is None:
        fig, ax = plt.subplots(figsize=fig_size or style["fig_size"])
    else:
        fig = ax.figure

    ax.set_prop_cycle(color=list(style["palette"]))
    ax.xaxis.label.set_size(label_size)
    ax.yaxis.label.set_size(label_size)
    if label:
        ax.set_xlabel(label[0])
        ax.set_ylabel(label[1])
    return fig, ax, style, tick_size, legend_size


def draw(
    ax,
    x: List[float],
    y: List[float],
    color_key: str | int | None,
    marker_key: str | int,
    label: str,
):
    """Draw a line with markers on the given axes.

    Args:
        ax: The axes to draw on.
        x (List[float]): x values.
        y (List[float]): y values.
        color_key (str | int | None): Color name, index, raw Matplotlib color,
            or None to use the active theme palette cycle.
        marker_key (str | int): Marker name or index.
        label (str): Label for the line.
    """
    color = resolve_color_key(color_key)
    marker_style, marker_size = resolve_marker_key(marker_key)
    style = get_current_style()
    color_kwargs = {"color": color} if color is not None else {}

    (line,) = ax.plot(
        x,
        y,
        marker=marker_style,
        markersize=marker_size * float(style["marker_scale"]),
        markeredgewidth=float(style["marker_edge_width"]),
        linewidth=float(style["line_width"]),
        label=label,
        zorder=3,
        **color_kwargs,
    )
    resolved_color = line.get_color()
    line.set_markerfacecolor(new_alpha(to_rgba(resolved_color), MARKER_FILL_ALPHA))
    line.set_markeredgecolor(marker_edge_color(resolved_color))


def draw_bar(
    ax,
    x: List[float],
    y: List[float],
    color_key: str | int | None,
    label: str,
    width: float = 0.35,
    pattern_key: str | int | None = None,
    bottom: List[float] | None = None,
):
    """Draw a bar on the given axes.

    Args:
        ax: The axes to draw on.
        x (List[float]): x positions.
        y (List[float]): bar heights.
        color_key (str | int | None): Color name, index, raw Matplotlib color,
            or None to use the active theme palette cycle.
        label (str): Label for the bar.
        width (float): Bar width. Defaults to 0.35.
        pattern_key (str | int | None): Hatch pattern name, index, raw Matplotlib
            hatch string, or None.
        bottom (List[float] | None): Bar baselines, for stacking. Defaults to 0.
    """
    color = resolve_color_key(color_key)
    pattern = resolve_pattern_key(pattern_key)
    style = get_current_style()
    bar_alpha = float(style["bar_alpha"])
    bar_edge_color = str(style["bar_edge_color"])
    color_kwargs = {"edgecolor": bar_edge_color}
    if color is not None:
        color_kwargs["facecolor"] = new_alpha(to_rgba(color), bar_alpha)

    container = ax.bar(
        x,
        y,
        width,
        bottom=bottom,
        linewidth=float(style["bar_edge_width"]),
        hatch=pattern,
        label=label,
        zorder=3,
        **color_kwargs,
    )
    for patch in container.patches:
        if color is None:
            patch.set_facecolor(new_alpha(to_rgba(patch.get_facecolor()), bar_alpha))
        patch.set_edgecolor(bar_edge_color)
        patch.set_alpha(None)
