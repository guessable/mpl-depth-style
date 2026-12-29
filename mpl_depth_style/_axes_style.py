"""Opt-in styles for Matplotlib figures and 3D axes."""

from functools import partial

import matplotlib as mpl
from matplotlib.font_manager import weight_dict
from matplotlib.patheffects import Stroke
from matplotlib.text import Text
from mpl_toolkits.mplot3d import Axes3D


_AXIS_COLOR = "0.1294"
_AXIS_LINEWIDTH = .5
_LABEL_SCALE = 1.1
_FIGURE_HOOK = f"{__name__}:_style_figure"
# Seven colors from Paul Tol's dark palette for use on a white background.
# https://sronpersonalpages.nl/~pault/
_SERIES_COLORS = ("#4477BB", "#CC4466", "#117788", "#775500", "#882288", "#228833", "#444444")
# Keep the light theme's RGB values at full precision for vector output.
_CLASSIC_COLORS = (
    (.066, .443, .745),
    (.866, .329, .000),
    (.929, .694, .125),
    (.521, .086, .819),
    (.231, .666, .196),
    (.184, .745, .937),
    (.819, .015, .545),
)
_CLASSIC_DEFAULTS = {
    "figure.facecolor": "#f5f5f5",
    "savefig.facecolor": "white",
    "text.color": _AXIS_COLOR,
    "axes.autolimit_mode": "round_numbers",
    "axes.xmargin": 0.,
    "axes.ymargin": 0.,
    "figure.subplot.left": .13,
    "figure.subplot.right": .905,
    "figure.subplot.top": .925,
    "lines.linewidth": .5,
    "axes.linewidth": .5,
    "legend.linewidth": .5,
    "legend.handlelength": 30 / 9,
    "xtick.major.width": .5,
    "ytick.major.width": .5,
    "xtick.minor.width": .5,
    "ytick.minor.width": .5,
    "xtick.color": _AXIS_COLOR,
    "ytick.color": _AXIS_COLOR,
    "grid.major.color": _AXIS_COLOR,
    "grid.minor.color": _AXIS_COLOR,
    "grid.minor.alpha": .25,
    "grid.minor.linewidth": .5,
    "grid.minor.linestyle": ":",
}


def _is_default_color(color, key):
    # Color specifications can also be RGB arrays.
    return isinstance(color, str) and color == mpl.rcParamsDefault[key]


def _style_overrides(rc, classic):
    # Only undo settings this preset changed, leaving later user edits intact.
    previous = getattr(rc["axes.prop_cycle"], "_mpl_depth_restore", {})
    overrides = {key: old for key, old in previous.items()
                 if isinstance(rc[key], (float, str)) and rc[key] == _CLASSIC_DEFAULTS[key]}
    cycle = mpl.cycler(color=_CLASSIC_COLORS if classic else _SERIES_COLORS)
    if classic:
        # rc_context restores the cycle along with its settings, even when nested.
        restore = {}
        for key, value in _CLASSIC_DEFAULTS.items():
            current = overrides.get(key, rc[key])
            default = mpl.rcParamsDefault["grid.color" if key == "grid.major.color" else key]
            if current is None or (isinstance(current, (float, str)) and current == default):
                restore[key] = current
                overrides[key] = value
        # With a custom canvas, keep savefig's normal background inheritance.
        if "figure.facecolor" not in restore and "savefig.facecolor" in restore:
            overrides["savefig.facecolor"] = restore.pop("savefig.facecolor")
        cycle._mpl_depth_restore = restore
    overrides["axes.prop_cycle"] = cycle
    return overrides


def _classic_active():
    return hasattr(mpl.rcParams["axes.prop_cycle"], "_mpl_depth_restore")


class _BoldMathTitle(Text):
    def get_path_effects(self):
        effects = super().get_path_effects()
        weight = self.get_fontweight()
        if not effects and float(weight_dict.get(weight, weight)) >= 600:
            if any(self._preprocess_math(line)[1] is True for line in self.get_text().splitlines()):
                # Stroke the original glyph paths to preserve the chosen math font.
                return [Stroke(linewidth=self.get_fontsize() * 0.025, joinstyle="round")]
        return effects


def _set_title(set_title, owner, *args, **kwargs):
    title = set_title(owner, *args, **kwargs)
    if type(title) is Text:
        # Keep the existing artist, its position and the original title string.
        title.__class__ = _BoldMathTitle
    return title


def _style_figure(figure):
    figure.suptitle = partial(_set_title, type(figure).suptitle, figure)

    def style_current_axes(owner):
        if owner.axes:
            ax = owner.gca()
            if getattr(ax.set_title, "func", None) is not _set_title:
                ax.set_title = partial(_set_title, type(ax).set_title, ax)
                if ax.get_label() == "<colorbar>" and _classic_active():
                    ax.tick_params(which="both", labelsize=.9 * mpl.rcParams["font.size"])

    figure.add_axobserver(style_current_axes)


def plot_rc(
    grid=False, tick_direction=None, tick_right=None, tick_top=None,
    save_dpi=300, save_bbox="tight", save_pad_inches=.05, font_family="serif",
    font_serif=("Arial", "Helvetica", "DejaVu Sans"), *, style="default",
):
    """Apply figure defaults and a seven-color series cycle.

    Call before creating the figure. At Matplotlib's default 10 pt base
    size, axis labels and axes titles are 11 pt and legends are 9 pt.
    Changing ``font.size`` before the call scales these sizes together.
    Figure and axes titles use bold weight, including MathText in figures
    created with pyplot.
    Title formulas retain their configured math font.
    The default preset keeps native line widths and outward ticks.
    The classic light preset uses thin strokes, inward ticks on all four
    sides, and a light gray canvas that exports on white by default.
    Use a Matplotlib `rc_context` to limit the changes to one figure and
    `ax3D_setting` to style an individual 3D subplot.

    Parameters
    ----------
    grid : bool, default False
        Show the 2D grid. Matplotlib selects major ticks on both axes by default.
    tick_direction : {"in", "out"} or None, default None
        Direction of tick marks on 2D axes and colorbars. None selects
        "out" for the default style and "in" for the classic style.
    tick_right, tick_top : bool or None, default None
        Show both marks and labels on the right or top when True. False
        hides both. None shows only marks in the classic style and hides
        both in the default style.
    save_dpi : float, default 300
        Default output resolution in dots per inch.
    save_bbox : {"tight", "standard"}, default "tight"
        Crop to the artists or export the whole figure canvas.
    save_pad_inches : float, default 0.05
        Padding in inches around a tight export.
    font_family : str, default "serif"
        Matplotlib font family passed to `my_mpl_style.plot_rc`.
    font_serif : sequence of str
        Font candidates used with the serif family. The default is
        ``("Arial", "Helvetica", "DejaVu Sans")``.
    style : {"default", "classic"}, keyword-only, default "default"
        "default" uses the dark seven-color cycle and 20% grid opacity.
        "classic" uses a blue-to-magenta series cycle, 0.5 pt strokes,
        15% grid opacity and automatic limits rounded to major ticks.
        Both styles keep the active scalar colormap.

    Returns
    -------
    None
        Update Matplotlib's `rcParams` in place.

    Raises
    ------
    ValueError
        If the style or tick direction is unknown.
    """
    if style not in ("default", "classic"):
        raise ValueError(f"style must be 'default' or 'classic', got {style!r}")

    from my_mpl_style import plot_rc as base_plot_rc

    classic = style == "classic"
    if tick_direction is None:
        tick_direction = "in" if classic else "out"
    rc = mpl.rcParams
    overrides = _style_overrides(rc, classic)
    # Keep the shared grid settings used by mplot3d intact.
    base_plot_rc(
        grid=False, tick_direction=tick_direction,
        save_dpi=save_dpi, save_bbox=save_bbox, save_pad_inches=save_pad_inches,
        font_family=font_family, font_serif=font_serif,
    )
    size = rc["font.size"]
    rc.update({
        **overrides,
        "figure.titleweight": "bold",
        "axes.grid": bool(grid),
        "axes.axisbelow": True,
        "axes.labelsize": size * _LABEL_SCALE,
        "axes.titlesize": size * _LABEL_SCALE,
        "axes.titleweight": "bold",
        "grid.major.linewidth": .5,
        "grid.major.alpha": .15 if classic else .2,
        "legend.fontsize": size * .9,
        "legend.loc": "upper right",
        "legend.fancybox": False,
        "legend.framealpha": 1,
        "xtick.top": classic if tick_top is None else bool(tick_top),
        "xtick.labeltop": bool(tick_top),
        "ytick.right": classic if tick_right is None else bool(tick_right),
        "ytick.labelright": bool(tick_right),
    })
    for key in ("axes.edgecolor", "axes.labelcolor"):
        if _is_default_color(rc[key], key):
            rc[key] = _AXIS_COLOR
    if _is_default_color(rc["legend.edgecolor"], "legend.edgecolor"):
        rc["legend.edgecolor"] = "inherit"
    if rc["grid.major.color"] is None:
        rc["grid.major.color"] = mpl.rcParamsDefault["grid.color"]
    if _FIGURE_HOOK not in rc["figure.hooks"]:
        rc["figure.hooks"] = [*rc["figure.hooks"], _FIGURE_HOOK]


def _axis_width(width, rc_key):
    return _AXIS_LINEWIDTH if width == mpl.rcParamsDefault[rc_key] else width


def ax3D_setting(
    ax=None, xlim=None, ylim=None, zlim=None, *,
    xticks=None, yticks=None, zticks=None, aspect="equal", box_aspect=None,
    xticks_pad=-5, yticks_pad=-5, zticks_pad=0, box_on=False,
    xtick_length=.025, ytick_length=.025, ztick_length=.025, grid=None,
):
    """Apply an orthographic view, light grid, and projected ticks to a 3D axes.

    Draw dark gray axes with 0.5-point default strokes. Tick labels and
    scientific notation offsets use the base font size. Axis labels are
    10% larger. All three use regular weight.

    Parameters
    ----------
    ax : Axes3D or None, default None
        A Matplotlib ``3d`` or ``vtk3d`` axes. Use the current axes if omitted.
    xlim, ylim, zlim : pair of float or None, default None
        Limits in data units. Use the current limits and autoscaling mode
        for an axis when its limits are omitted.
    xticks, yticks, zticks : array_like or None, default None
        Tick locations in data units. Use the existing locator for an axis
        when its ticks are omitted.
    aspect : {"auto", "equal"}, default "equal"
        Automatic or equal data-unit proportions.
    box_aspect : triple of float or None, default None
        Relative XYZ box lengths. Supply a triple to override the proportions
        set by `aspect`.
    xticks_pad, yticks_pad : float, default -5
        X and Y tick-label padding in points.
    zticks_pad : float, default 0
        Adjust the Z tick-label gap, which is ``max(0, 2 + zticks_pad)`` points.
    box_on : bool, default False
        Draw the back pane outlines in gray by default. Use `True` to match
        their color to the axis lines.
    xtick_length, ytick_length, ztick_length : float, default 0.025
        Non-negative outward tick lengths as fractions of the longest
        projected axis. Zero hides the marks and keeps the tick labels.
    grid : bool or None, default None
        Show or hide the 3D grid. Keep its current visibility when omitted.
        Visible grid lines use 15% opacity.

    Returns
    -------
    None
        Modify the axes in place.

    Raises
    ------
    TypeError
        If the selected axes is two-dimensional or is not a Matplotlib 3D axes.
    ValueError
        If no current axes exists or a supplied value is invalid.
    """
    if ax is None:
        from matplotlib import pyplot as plt

        if not plt.get_fignums() or not plt.gcf().axes:
            raise ValueError("ax3D_setting() requires an existing 3D axes")
        ax = plt.gca()
    if not isinstance(ax, Axes3D):
        raise TypeError("ax must be a Matplotlib 3D axes")

    from my_mpl_style import ax_setting3D

    axes = (ax.xaxis, ax.yaxis, ax.zaxis)
    # The upstream helper assigns its own pane and grid line widths.
    widths = [(axis.pane.get_linewidth(), axis._axinfo["grid"]["linewidth"]) for axis in axes]
    bounds = (xlim, ylim, zlim)
    limits = [getattr(ax, f"get_{name}lim")() if pair is None else pair
              for name, pair in zip("xyz", bounds)]
    # The upstream helper applies manual limits on all three axes.
    autoscale = {name: getattr(ax, f"get_autoscale{name}_on")()
                 for name, pair in zip("xyz", bounds) if pair is None}
    try:
        ax_setting3D(
            ax, *limits, xticks=xticks, yticks=yticks, zticks=zticks,
            aspect=aspect, box_aspect=box_aspect,
            xticks_pad=xticks_pad, yticks_pad=yticks_pad, zticks_pad=zticks_pad,
            box_on=box_on, xtick_length=xtick_length, ytick_length=ytick_length,
            ztick_length=ztick_length,
        )
    finally:
        for name, enabled in autoscale.items():
            getattr(ax, f"set_autoscale{name}_on")(enabled)

    if grid is not None:
        ax.grid(grid)

    # Let the screen or export canvas show around the projected 3D box.
    if _classic_active() and mpl.colors.same_color(ax.get_facecolor(), mpl.rcParamsDefault["axes.facecolor"]):
        ax.set_facecolor("none")

    size = mpl.rcParams["font.size"]
    lengths = (xtick_length, ytick_length, ztick_length)
    for axis, (pane_width, grid_width), length in zip(axes, widths, lengths):
        if _is_default_color(axis.line.get_color(), "axes.edgecolor"):
            axis.line.set_color(_AXIS_COLOR)
        color = axis.line.get_color()
        axis.line.set_linewidth(_axis_width(axis.line.get_linewidth(), "axes.linewidth"))
        axis.pane.set_linewidth(_axis_width(pane_width, "patch.linewidth"))
        if box_on:
            axis.pane.set_edgecolor(color)
        # mplot3d reads these per-axis settings when it draws ticks and grid lines.
        tick_axis = "ytick" if axis.axis_name == "y" else "xtick"
        tick_widths = axis._axinfo["tick"]["linewidth"]
        tick_widths[True] = _axis_width(tick_widths[True], f"{tick_axis}.major.width")
        tick_widths[False] = _axis_width(tick_widths[False], f"{tick_axis}.minor.width")
        axis._axinfo["grid"].update(color=mpl.colors.to_rgba(color, .15),
                                    linewidth=_axis_width(grid_width, "grid.linewidth"))
        # mplot3d restores tick-line visibility on every draw.
        axis.set_tick_params(which="both", color=color if length else "none",
                             labelcolor=color, labelsize=size)
        if _is_default_color(axis.label.get_color(), "axes.labelcolor"):
            axis.label.set_color(color)
        axis.label.set(fontsize=size * _LABEL_SCALE, fontweight="normal")
        axis.get_offset_text().set(color=color, fontsize=size, fontweight="normal")
        # Matplotlib copies label properties from the first tick when adding ticks.
        for tick in (*axis.majorTicks, *axis.minorTicks):
            tick.label1.set_fontweight("normal")
            tick.label2.set_fontweight("normal")
