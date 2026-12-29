import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backend_bases import MouseButton, MouseEvent
from mpl_toolkits.mplot3d import Axes3D, proj3d
import numpy as np
import pytest

import mpl_depth_style as m


@pytest.fixture(autouse=True)
def close_figures():
    yield
    for number in plt.get_fignums():
        for ax in plt.figure(number).axes:
            if isinstance(ax, m.VtkAxes):
                ax.remove()
    plt.close("all")


def _figure(projection="vtk3d", **kwargs):
    return plt.subplots(figsize=(5, 4), dpi=96, subplot_kw={"projection": projection, **kwargs})


def _pixel(ax, point):
    x, y, _ = proj3d.proj_transform(*point, ax.get_proj())
    col, row = np.rint(ax.transData.transform((x, y))).astype(int)
    pixels = np.asarray(ax.figure.canvas.buffer_rgba())
    return pixels[len(pixels) - 1 - row, col, :3]


def test_identical_native_axes():
    frames = []
    for name in ("3d", "vtk3d"):
        fig, ax = _figure(name)
        ax.set(xlim=(-2, 2), ylim=(1, 3), zlim=(0, 4),
               xlabel=r"$x$", ylabel=r"$y$", zlabel=r"$u$")
        ax.set_box_aspect((1, 2, 1))
        ax.view_init(elev=24, azim=46, roll=8)
        ax.tick_params(axis="z", colors="purple", labelsize=7)
        ax.zaxis.set_major_locator(matplotlib.ticker.MultipleLocator(1))
        ax.text(0, 2, 3, r"$f(x,y)$")
        fig.canvas.draw()
        frames.append(np.asarray(fig.canvas.buffer_rgba()).copy())
    np.testing.assert_array_equal(*frames)


def test_axes_defaults_and_explicit_controls():
    fig, ax = _figure()
    _, native = _figure("3d")
    assert (ax.elev, ax.azim, ax.roll) == (native.elev, native.azim, native.roll)
    assert ax.get_aspect() == native.get_aspect() == "auto"
    assert ax._focal_length == native._focal_length
    np.testing.assert_allclose(ax.get_box_aspect(), native.get_box_aspect())
    ax.plot([0,4],[0,2],[0,1])
    native.plot([0,4],[0,2],[0,1])
    fig.canvas.draw()
    np.testing.assert_allclose(ax.get_w_lims(), native.get_w_lims())
    np.testing.assert_allclose(ax.get_box_aspect(), native.get_box_aspect())
    ax.set_box_aspect((1,1,1))
    ax.set_zlim(0,3)
    fig.canvas.draw()
    np.testing.assert_allclose(ax.get_box_aspect()/ax.get_box_aspect()[2],[1,1,1])
    ax.clear()
    native.clear()
    assert ax.xaxis.pane.get_fill() == native.xaxis.pane.get_fill()
    assert ax.xaxis.get_major_ticks()[0].get_pad() == native.xaxis.get_major_ticks()[0].get_pad()
    for options in ({}, {"aspect": "auto"}):
        _, supplied = _figure(azim=105, elev=15, proj_type="persp", box_aspect=(1,1,2), **options)
        assert (supplied.elev,supplied.azim) == (15,105)
        assert np.isfinite(supplied._focal_length)
        np.testing.assert_allclose(supplied.get_box_aspect()/supplied.get_box_aspect()[0],[1,1,2])


@pytest.mark.parametrize("projection", ["3d", "vtk3d"])
def test_ax3D_setting_uses_and_preserves_current_axes_state(projection):
    fig, ax = _figure(projection)
    ax.grid(True)
    ax.plot([0, 4], [0, 2], [0, 1])
    ax.set_xlim(-1, 5)
    limits = ax.get_w_lims()
    locator = ax.yaxis.get_major_locator()

    assert m.ax3D_setting() is None
    np.testing.assert_allclose(ax.get_w_lims(), limits)
    assert not ax.get_autoscalex_on()
    assert ax.get_autoscaley_on() and ax.get_autoscalez_on()
    assert ax.yaxis.get_major_locator() is locator
    assert ax.get_aspect() == "equal"
    assert np.isinf(ax._focal_length)
    assert (ax.elev, ax.azim) == (30, -127.5)
    fig.canvas.draw()
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        assert axis.pane.get_edgecolor() == matplotlib.colors.to_rgba("gray")
        assert not axis.pane.get_fill()
        assert axis.line.get_linewidth() == .5
        assert axis.pane.get_linewidth() == .5
        tick_line = axis.get_major_ticks()[1].tick1line
        points = tick_line.get_transform().transform(tick_line.get_xydata())
        np.testing.assert_allclose(np.linalg.norm(points[1] - points[0]),
                                   .025 * ax._style3d_geometry.longest)

    ax.plot([0, 1], [0, 7], [0, 2])
    assert ax.get_ylim()[1] >= 7

    ax.xaxis.line.set_linewidth(1.2)
    ax.xaxis.pane.set_linewidth(1.4)
    m.ax3D_setting(ax, xlim=(-2, 6), xticks=[-2, 0, 6], zticks=[],
                 aspect="auto", box_aspect=(1, 2, 3), xticks_pad=-3,
                 box_on=True, xtick_length=.01)
    fig.canvas.draw()
    np.testing.assert_allclose(ax.get_xlim(), (-2, 6))
    np.testing.assert_array_equal(ax.get_xticks(), [-2, 0, 6])
    assert ax.get_zticks().size == 0
    assert ax.get_aspect() == "auto"
    assert ax.xaxis.get_major_ticks()[0].get_pad() == -3
    box = ax.get_box_aspect()
    np.testing.assert_allclose(box / box[0], (1, 2, 3))
    assert ax.xaxis.line.get_linewidth() == 1.2
    assert ax.xaxis.pane.get_linewidth() == 1.4
    assert ax.xaxis.pane.get_edgecolor() == matplotlib.colors.to_rgba(ax.xaxis.line.get_color())
    assert ax.xaxis.get_major_ticks()[0].tick1line.get_linewidth() == .5
    assert ax.xaxis._style3d_extension.length == .01
    np.testing.assert_allclose(ax.xaxis.gridlines.get_colors(), [[.1294, .1294, .1294, .15]])
    np.testing.assert_allclose(ax.xaxis.gridlines.get_linewidths(), [.5])


def test_ax3D_setting_requires_a_3d_axes():
    with pytest.raises(ValueError, match="existing 3D axes"):
        m.ax3D_setting()
    assert not plt.get_fignums()
    _, ax = plt.subplots()
    with pytest.raises(TypeError, match="Matplotlib 3D axes"):
        m.ax3D_setting(ax)


@pytest.mark.parametrize("projection", ["3d", "vtk3d"])
def test_ax3D_setting_styles_current_and_new_tick_labels(projection):
    with plt.rc_context({"xtick.labelsize": 16, "ytick.labelsize": 16,
                         "font.weight": "bold"}):
        fig, ax = _figure(projection)
        m.ax3D_setting(ax, xticks=[0], yticks=[0], zticks=[])
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            axis.set_ticks([0, 0.25, 0.5])
            axis.set_ticks([0.125, 0.375], minor=True)
        ax.view_init(elev=20, azim=45)
        fig.canvas.draw()

        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            assert axis.label.get_fontsize() == 11
            assert axis.label.get_fontweight() == "normal"
            assert axis.get_offset_text().get_fontsize() == 10
            assert axis.get_offset_text().get_fontweight() == "normal"
            assert axis.label.get_color() == axis.line.get_color() == "0.1294"
            for tick in (*axis.get_major_ticks(), *axis.get_minor_ticks()):
                assert tick.tick1line.get_color() == "0.1294"
                for label in (tick.label1, tick.label2):
                    assert label.get_fontsize() == 10
                    assert label.get_fontweight() == "normal"
                    assert label.get_color() == "0.1294"
        assert matplotlib.rcParams["xtick.labelsize"] == 16
        assert matplotlib.rcParams["ytick.labelsize"] == 16
        assert matplotlib.rcParams["font.weight"] == "bold"


def test_plot_rc_styles_2d_and_preserves_3d_grid_and_panes():
    from my_mpl_style import plot_rc as base_plot_rc

    with plt.rc_context():
        base_plot_rc(grid=True)
        grid_width = matplotlib.rcParams["grid.linewidth"]
        grid_rgba = matplotlib.colors.to_rgba(matplotlib.rcParamsDefault["grid.color"], .2)

    original_cmap = matplotlib.rcParams["image.cmap"]
    native_grid = {"axes3d.grid": False, "grid.color": "purple", "grid.linewidth": 1.25}
    native_grid.update({f"axes3d.{axis}axis.panecolor": (.2, .4, .6, .7) for axis in "xyz"})
    with plt.rc_context(native_grid):
        matplotlib.rcParams["image.cmap"] = "plasma"
        matplotlib.rcParams["grid.major.alpha"] = .8
        matplotlib.rcParams["grid.major.linewidth"] = 1.8
        m.plot_rc()
        assert matplotlib.rcParams["font.family"] == ["serif"]
        assert matplotlib.rcParams["font.serif"] == ["Arial", "Helvetica", "DejaVu Sans"]
        assert matplotlib.rcParams["mathtext.fontset"] == "cm"
        assert matplotlib.rcParams["axes.formatter.use_mathtext"]
        _, lines = plt.subplots()
        line, = lines.plot([0, 1], [0, 1], label="Example")
        assert line.get_linewidth() == matplotlib.rcParamsDefault["lines.linewidth"]
        tick = lines.xaxis.get_major_ticks()[0]
        assert tick.get_tickdir() == matplotlib.rcParamsDefault["xtick.direction"]
        assert tick.label1.get_fontsize() == 10
        assert tick.label1.get_fontweight() == "normal"
        assert tick.tick1line.get_markeredgewidth() == matplotlib.rcParamsDefault["xtick.major.width"]
        for spine in lines.spines.values():
            assert spine.get_visible()
            assert spine.get_linewidth() == matplotlib.rcParamsDefault["axes.linewidth"]
        label = lines.set_xlabel("Time")
        title = lines.set_title("Example")
        assert (label.get_fontsize(), label.get_fontweight()) == (11, "normal")
        assert (title.get_fontsize(), title.get_fontweight()) == (11, "bold")
        assert not any(line.get_visible() for line in lines.get_xgridlines())
        legend = lines.legend()
        assert legend.get_frame_on()
        assert legend.get_frame().get_alpha() == 1
        assert legend.get_frame().get_linewidth() == matplotlib.rcParamsDefault["patch.linewidth"]
        assert legend.get_texts()[0].get_fontsize() == 9
        assert isinstance(legend.get_frame().get_boxstyle(), matplotlib.patches.BoxStyle.Square)

        fig, ax = _figure()
        surface = ax.plot_surface([0, 1], [0, 1], [[0, 1], [1, 0]], cmap=plt.get_cmap())
        fig.canvas.draw()
        assert surface.get_cmap().name == plt.get_cmap().name == "plasma"
        assert {name: matplotlib.rcParams[name] for name in native_grid} == native_grid
        assert all(axis.pane.get_facecolor()[-1] == .7 for axis in (ax.xaxis, ax.yaxis, ax.zaxis))
        assert not ax._draw_grid
        assert ax.xaxis._axinfo["grid"]["color"] == "purple"
        assert ax.xaxis._axinfo["grid"]["linewidth"] == 1.25
        assert (ax.set_title("Surface").get_fontsize(), ax.title.get_fontweight()) == (11, "bold")

        m.ax3D_setting(ax, grid=True)
        fig.canvas.draw()
        assert ax._draw_grid
        assert all(axis.pane.get_facecolor()[-1] == 0 for axis in (ax.xaxis, ax.yaxis, ax.zaxis))
        assert ax.xaxis.gridlines.get_segments()
        np.testing.assert_allclose(ax.xaxis.gridlines.get_colors(), [[.1294, .1294, .1294, .15]])

        m.plot_rc(grid=True, tick_top=True, tick_right=True,
                  tick_direction="in", save_dpi=180, save_bbox="standard")
        _, custom = plt.subplots()
        assert custom.xaxis.get_major_ticks()[0].tick2line.get_visible()
        assert custom.yaxis.get_major_ticks()[0].tick2line.get_visible()
        assert custom.xaxis.get_major_ticks()[0].get_tickdir() == "in"
        assert all(line.get_visible() for line in custom.get_xgridlines())
        assert all(matplotlib.colors.to_rgba(line.get_color(), line.get_alpha()) == grid_rgba
                   for line in custom.get_xgridlines())
        assert all(line.get_linewidth() == grid_width for line in custom.get_xgridlines())
        assert not matplotlib.rcParams["axes3d.grid"]
        _, grid_off = _figure("3d")
        grid_off.grid(True)
        m.ax3D_setting(grid_off, grid=False)
        assert not grid_off._draw_grid
        m.ax3D_setting(grid_off)
        assert not grid_off._draw_grid
        assert matplotlib.rcParams["savefig.dpi"] == 180
        assert matplotlib.rcParams["savefig.bbox"] is None

        m.plot_rc()
        _, defaults = plt.subplots()
        assert not defaults.xaxis.get_major_ticks()[0].tick2line.get_visible()
        assert not defaults.yaxis.get_major_ticks()[0].tick2line.get_visible()
        defaults.grid(True)
        assert all(line.get_alpha() == .2 and line.get_linewidth() == grid_width
                   for line in defaults.get_xgridlines())

    assert matplotlib.rcParams["image.cmap"] == original_cmap


def test_plot_rc_keeps_the_active_theme_and_scales_from_base_font_size():
    theme = {
        "font.size": 12, "font.weight": "medium", "axes.labelweight": "bold",
        "figure.facecolor": "#222222", "axes.facecolor": "#333333",
        "axes.edgecolor": "white", "axes.labelcolor": "lightgray",
        "axes.spines.top": False, "xtick.bottom": False, "ytick.labelleft": False,
        "legend.frameon": False, "legend.facecolor": "inherit",
        "grid.major.color": "silver", "grid.linestyle": "--",
        "grid.minor.alpha": .08, "axes.grid.axis": "y",
    }
    with plt.rc_context(theme):
        m.plot_rc(grid=True)
        m.plot_rc(grid=True)
        assert {key: matplotlib.rcParams[key] for key in theme} == theme
        _, ax = plt.subplots()
        assert not ax.spines["top"].get_visible()
        assert ax.set_xlabel("Time").get_fontsize() == pytest.approx(13.2)
        assert ax.set_title("Signal").get_fontsize() == pytest.approx(13.2)
        ax.plot([0, 1], label="Example")
        legend = ax.legend()
        assert not legend.get_frame_on()
        assert legend.get_texts()[0].get_fontsize() == pytest.approx(10.8)
        assert not any(line.get_visible() for line in ax.get_xgridlines())
        assert all(line.get_linestyle() == "--" for line in ax.get_ygridlines())


@pytest.mark.parametrize("projection", ["3d", "vtk3d"])
def test_ax3D_setting_preserves_theme_and_can_hide_tick_marks(projection):
    with plt.rc_context({"font.size": 12, "axes.edgecolor": "navy", "grid.linestyle": ":"}):
        fig, ax = _figure(projection)
        ax.set_zlabel("Height", color="purple")
        m.ax3D_setting(ax, xtick_length=0, grid=True)
        fig.canvas.draw()
        tick = ax.xaxis.get_major_ticks()[1]
        assert matplotlib.colors.to_rgba(tick.tick1line.get_color())[-1] == 0
        assert tick.label1.get_visible() and tick.label1.get_color() == "navy"
        assert tick.label1.get_fontsize() == 12
        assert ax.zaxis.label.get_fontsize() == pytest.approx(13.2)
        assert ax.zaxis.label.get_color() == "purple"
        assert ax.xaxis._axinfo["grid"]["linestyle"] == ":"
        assert ax.yaxis.get_major_ticks()[1].tick1line.get_color() == "navy"
        m.ax3D_setting(ax)
        fig.canvas.draw()
        assert tick.tick1line.get_color() == "navy"


def test_plot_rc_classic_strokes_ticks_and_colors():
    with plt.rc_context({"image.cmap": "inferno"}):
        m.plot_rc(style="classic", grid=True)
        fig, ax = plt.subplots()
        colors = []
        for i in range(8):
            line, = ax.plot([0, 1], [i, i + 1], label=str(i))
            colors.append(matplotlib.colors.to_hex(line.get_color()))
        assert colors == ["#1171be", "#dd5400", "#edb120", "#8516d1", "#3baa32",
                          "#2fbeef", "#d1048b", "#1171be"]
        np.testing.assert_allclose(line.get_color(), (.066, .443, .745))
        legend = ax.legend()
        assert line.get_linewidth() == legend.get_frame().get_linewidth() == .5
        assert legend.handlelength * legend.get_texts()[0].get_fontsize() == pytest.approx(30)
        assert all(spine.get_linewidth() == .5 for spine in ax.spines.values())
        for axis in (ax.xaxis, ax.yaxis):
            tick = axis.get_major_ticks()[0]
            assert tick.get_tickdir() == "in"
            assert tick.tick1line.get_visible() and tick.tick2line.get_visible()
            assert tick.label1.get_visible() and not tick.label2.get_visible()
            assert tick.tick1line.get_markeredgewidth() == .5
            assert tick.gridline.get_alpha() == .15
            assert tick.gridline.get_linewidth() == .5

        _, scene = _figure()
        line, = scene.plot([0, 1], [0, 1])
        assert matplotlib.colors.to_hex(line.constant_color) == colors[0]
        assert scene.get_aspect() == "auto"
        surface = scene.plot_surface([0, 1], [0, 1], [[0, 1], [1, 0]], values=[[0, 1], [1, 0]])
        assert surface.get_cmap().name == "inferno"
        m.ax3D_setting(scene)
        assert (scene.elev, scene.azim) == (30, -127.5)
        assert scene.get_facecolor()[-1] == 0
        fig.canvas.draw()


def test_classic_light_canvas_export_and_limits(tmp_path):
    with plt.rc_context():
        m.plot_rc(style="classic")
        fig, ax = plt.subplots()
        ax.plot([0, 1], [.16, .83])
        title = ax.set_title("Example")
        fig.canvas.draw()
        assert matplotlib.colors.to_hex(title.get_color()) == "#212121"
        assert matplotlib.colors.to_hex(ax.get_facecolor()) == "#ffffff"
        np.testing.assert_array_equal(np.asarray(fig.canvas.buffer_rgba())[0, 0], [245, 245, 245, 255])
        np.testing.assert_allclose(ax.get_xlim(), [0, 1])
        for bound in ax.get_ylim():
            assert np.isclose(bound, ax.get_yticks()).any()

        png = tmp_path / "classic.png"
        fig.savefig(png, dpi=90)
        np.testing.assert_array_equal(plt.imread(png)[0, 0], [1, 1, 1, 1])
        fig.savefig(png, dpi=90, facecolor=fig.get_facecolor())
        np.testing.assert_allclose(plt.imread(png)[0, 0, :3], 245 / 255)


def test_classic_preserves_custom_theme():
    theme = {"figure.facecolor": "ivory", "axes.facecolor": "linen",
             "text.color": "navy", "axes.xmargin": .1, "legend.handlelength": 4.}
    with plt.rc_context(theme):
        m.plot_rc(style="classic")
        assert matplotlib.rcParams["savefig.facecolor"] == "auto"
        assert {k: matplotlib.rcParams[k] for k in theme} == theme
        _, ax = _figure()
        m.ax3D_setting(ax)
        assert ax.get_facecolor() == matplotlib.colors.to_rgba("linen")


def test_plot_rc_style_switches_are_scoped_and_reversible():
    with plt.rc_context({"axes.linewidth": 1.25, "xtick.major.width": .5, "grid.minor.alpha": .08}):
        m.plot_rc(True, "out", False, False)
        default = matplotlib.rcParams.copy()
        m.plot_rc(style="classic", grid=True)
        m.plot_rc(style="classic", grid=True)
        assert matplotlib.rcParams["axes.linewidth"] == 1.25
        assert matplotlib.rcParams["grid.minor.alpha"] == .08
        with plt.rc_context():
            m.plot_rc(style="default", grid=True)
            assert default == matplotlib.rcParams
        assert matplotlib.rcParams["lines.linewidth"] == .5
        m.plot_rc(grid=True)
        assert default == matplotlib.rcParams

        with pytest.raises(ValueError, match="style"):
            m.plot_rc(style="unknown")
        assert default == matplotlib.rcParams
        m.plot_rc(style="classic")
        matplotlib.rcParams["lines.linewidth"] = 2.25
        m.plot_rc()
        assert matplotlib.rcParams["lines.linewidth"] == 2.25


def test_plot_rc_classic_accepts_explicit_tick_settings():
    with plt.rc_context():
        m.plot_rc(style="classic", tick_direction="out", tick_top=False, tick_right=True)
        fig, ax = plt.subplots()
        top = ax.xaxis.get_major_ticks()[0]
        right = ax.yaxis.get_major_ticks()[0]
        assert not top.tick2line.get_visible() and not top.label2.get_visible()
        assert right.tick2line.get_visible() and right.label2.get_visible()
        data = ax.contourf(np.arange(9).reshape(3, 3))
        cb = fig.colorbar(data)
        horizontal = fig.colorbar(data, ax=ax, orientation="horizontal")
        fig.canvas.draw()
        assert cb.ax.yaxis.get_major_ticks()[0].label2.get_fontsize() == 9
        assert horizontal.ax.xaxis.get_major_ticks()[0].label1.get_fontsize() == 9
        assert ax.yaxis.get_major_ticks()[0].label1.get_fontsize() == 10
        tick = cb.ax.yaxis.get_major_ticks()[0]
        assert tick.get_tickdir() == "out"
        assert tick.tick2line.get_visible() and not tick.tick1line.get_visible()


@pytest.mark.parametrize("method", ["contour", "contourf"])
def test_contours_and_colorbars_use_native_tick_marks(method):
    def tick_marks():
        fig, ax = plt.subplots()
        contours = getattr(ax, method)(np.arange(9).reshape(3, 3), levels=4)
        vertical = fig.colorbar(contours, ax=ax)
        horizontal = fig.colorbar(contours, ax=ax, orientation="horizontal")
        fig.canvas.draw()

        styles = []
        for axis in (ax.xaxis, ax.yaxis, vertical.ax.yaxis, horizontal.ax.xaxis):
            tick = axis.get_major_ticks()[0]
            visible = tuple(mark for mark in (tick.tick1line, tick.tick2line) if mark.get_visible())
            assert visible
            styles.append((tick.get_tickdir(), tick.get_pad(), tuple(
                (mark.get_marker(), mark.get_markersize(), mark.get_markeredgewidth(), mark.get_color())
                for mark in visible
            )))
        return styles

    with plt.rc_context():
        plt.rcdefaults()
        expected = tick_marks()
        m.plot_rc()
        assert tick_marks() == expected


def test_plot_rc_bold_math_titles_preserve_the_math_font():
    from matplotlib.mathtext import MathTextParser
    from matplotlib.patheffects import Normal, Stroke

    source = r"Panel 1, $\alpha_2^3 + \frac{1}{x} = 4$"
    with plt.rc_context():
        m.plot_rc()
        fig = plt.figure()
        ax = fig.add_subplot(121)
        ax3d = fig.add_subplot(122, projection="vtk3d")
        regular = ax.set_title(source, loc="right", fontweight="normal")
        label = ax.set_xlabel(r"$\alpha_2$")
        titles = [ax.set_title(source), ax3d.set_title(source, loc="left"), fig.suptitle(source)]

    fig.canvas.draw()
    parser = MathTextParser("path")
    for title in titles:
        assert title.get_text() == source
        assert title.get_fontweight() == "bold"
        assert title.get_math_fontfamily() == "cm"
        assert title._preprocess_math(source) == (source, True)
        assert isinstance(title.get_path_effects()[0], Stroke)
        layout = parser.parse(source, prop=title.get_fontproperties())
        assert {"cmmi10", "cmr10"} <= {glyph[0].family_name for glyph in layout.glyphs}

    assert not regular.get_path_effects()
    assert label.get_math_fontfamily() == "cm"

    # Compare the same title on the path renderer with and without the stroke.
    bold_pixels = np.asarray(fig.canvas.buffer_rgba())[..., :3].sum()
    for title in titles:
        title.set_path_effects([Normal()])
    fig.canvas.draw()
    assert bold_pixels < np.asarray(fig.canvas.buffer_rgba())[..., :3].sum()


@pytest.mark.parametrize("projection", ["rectilinear", "3d", "vtk3d"])
def test_plot_rc_uses_seven_series_colors(projection):
    widths = {"lines.linewidth": 2.25, "axes.linewidth": 1.2,
              "legend.linewidth": 1.3, "xtick.major.width": .7, "ytick.minor.width": .4}
    with plt.rc_context(widths):
        m.plot_rc(grid=True)
        assert {key: matplotlib.rcParams[key] for key in widths} == widths
        _, ax = _figure(projection)
        ax.plot([0, 1], [0, 1], color="orange")
        colors = []
        for i in range(8):
            line, = ax.plot([0, 1], [i, i])
            color = line.constant_color if projection == "vtk3d" else line.get_color()
            colors.append(matplotlib.colors.to_hex(color))
        assert colors == ["#4477bb", "#cc4466", "#117788", "#775500", "#882288", "#228833",
                          "#444444", "#4477bb"]


@pytest.mark.parametrize("set_aspect_before_plot", [False, True])
@pytest.mark.parametrize("adjustable", ["box", "datalim"])
def test_equal_aspect_tracks_vtk_autoscaling(set_aspect_before_plot, adjustable):
    fig, ax = _figure()
    if set_aspect_before_plot:
        ax.set_aspect("equal", adjustable=adjustable)
    x, y = [0, 4], [0, 2]
    heights = np.array([[0., 1.], [0., 1.]])
    surface = ax.plot_surface(x, y, heights)
    if not set_aspect_before_plot:
        ax.set_aspect("equal", adjustable=adjustable)

    for scale in (1, 8):
        surface.set_heights(heights * scale)
        fig.canvas.draw()
        spans = np.ptp(np.reshape(ax.get_w_lims(), (3, 2)), axis=1)
        data_scale = ax.get_box_aspect() / spans
        np.testing.assert_allclose(data_scale, data_scale[0])

    ax.set_box_aspect((1, 1, 2))
    surface.set_heights(heights)
    fig.canvas.draw()
    box = ax.get_box_aspect()
    np.testing.assert_allclose(box / box[0], (1, 1, 2))


def test_matplotlib_defaults_supply_colormap_and_color_cycle():
    style = {"image.cmap": "inferno", "axes.facecolor": "gray", "axes.labelpad": 11,
             "axes.prop_cycle": matplotlib.cycler(color=["red", "green"])}
    with matplotlib.rc_context(style):
        _, ax = _figure()
        xyz = np.array([[0., 1.], [0., 1.]])
        assert all(axis.labelpad == 11 for axis in (ax.xaxis, ax.yaxis, ax.zaxis))
        ax.set_zlabel("Height", labelpad=14)
        assert ax.zaxis.labelpad == 14
        h = ax.plot_surface([0, 1], [0, 1], xyz, values=xyz)
        assert h.get_cmap().name == "inferno"
        assert ax.get_facecolor() == matplotlib.colors.to_rgba("gray")
        assert ax.plot_surface([0, 1], [0, 1], xyz, cmap="magma").get_cmap().name == "magma"
        surface = ax.plot_surface(xyz, xyz.T, xyz + xyz.T, cmap=None)
        assert surface.actor.GetProperty().GetColor() == (1., 0., 0.)
        lines = [ax.plot([0, 1], [0, 1], [i, i])[0] for i in (0, 1)]
        np.testing.assert_allclose([line.actor.GetProperty().GetColor() for line in lines],
                                   [matplotlib.colors.to_rgb("green"), (1., 0., 0.)])
        points = ax.scatter([0], [0], [0], color="red")
        assert points.actor.GetProperty().GetColor() == (1., 0., 0.)
        _, native = plt.subplots()
        assert native.plot([0, 1])[0].get_color() == "red"
        assert matplotlib.rcParams["image.cmap"] == "inferno"
        h.set_cmap("gray")
        ax.clear()
        assert all(axis.labelpad == 11 for axis in (ax.xaxis, ax.yaxis, ax.zaxis))
        assert ax.plot_surface([0, 1], [0, 1], xyz, values=xyz).get_cmap().name == "inferno"


@pytest.mark.parametrize("projection", ["persp", "ortho"])
def test_vtk_projection_and_depth(projection, monkeypatch):
    def mpl_surface(*args, **kwargs):
        pytest.fail("Matplotlib surface renderer invoked")
    monkeypatch.setattr(Axes3D, "plot_surface", mpl_surface)
    fig, ax = _figure(proj_type=projection)
    x, y = np.meshgrid([-1., 1.], [-1., 1.])
    ax.plot_surface(x, y, x, color="red", shade=False)
    ax.plot_surface(x, y, -x, color="blue", shade=False)
    ax.set(xlim=(-2, 2), ylim=(-1.5, 1.5), zlim=(-2, 2))
    ax.set_box_aspect((2, 1, 1.5))
    for elev, front in [(61, 1), (-61, -1)]:
        ax.view_init(elev=elev, azim=33, roll=12)
        fig.canvas.draw()
        np.testing.assert_array_equal(_pixel(ax, (.65, 0, .65*front)), [255,0,0] if front > 0 else [0,0,255])
        np.testing.assert_array_equal(_pixel(ax, (-.65, 0, .65*front)), [0,0,255] if front > 0 else [255,0,0])


def test_tight_export_includes_projected_axis_labels():
    fig, ax = _figure()
    m.ax3D_setting(ax)
    ax.set(xlabel="Distance", ylabel="Time")
    label = ax.set_zlabel("Amplitude", labelpad=24)
    for azimuth in (-127.5, -55):
        ax.view_init(elev=30, azim=azimuth)
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        bounds = fig.get_tightbbox(renderer).transformed(fig.dpi_scale_trans)
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            extent = axis.label.get_window_extent(renderer)
            assert bounds.padded(1e-6).contains(*extent.min)
            assert bounds.padded(1e-6).contains(*extent.max)
    label.set_visible(False)
    assert ax.get_tightbbox(renderer).width < bounds.width


def test_native_drag_colorbar_layout_and_export(tmp_path):
    fig = plt.figure(layout="constrained", figsize=(8, 4))
    ax = fig.add_subplot(121, projection="vtk3d")
    side = fig.add_subplot(122)
    side.plot([0,1], [0,1])
    x, y = np.meshgrid(np.linspace(-2,2,30), np.linspace(-2,2,20))
    h = ax.plot_surface(x, y, np.exp(x*np.sin(y)), cmap="viridis")
    fig.colorbar(h, ax=ax)
    h.set_clim(0,8)
    fig.canvas.draw()
    x0, y0 = ax.bbox.get_points().mean(axis=0)
    before = ax.get_proj().copy()
    for event, dx, dy in (("button_press_event",0,0), ("motion_notify_event",24,18),
                          ("button_release_event",24,18)):
        MouseEvent(event, fig.canvas, x0+dx, y0+dy, button=MouseButton.LEFT)._process()
    assert not np.allclose(before, ax.get_proj())
    assert isinstance(h, matplotlib.artist.Artist)
    assert h.get_clim() == (0,8)
    for suffix in ("png", "pdf", "svg"):
        f = tmp_path / f"surface.{suffix}"
        fig.savefig(f)
        assert f.stat().st_size > 1000
    assert "<image" in (tmp_path / "surface.svg").read_text(encoding="utf8")
    h.remove()
    assert h not in ax.artists and ax.renderer.GetActors().GetNumberOfItems() == 0
    ax.clear()
    ax.plot_surface(x, y, x+y)
    fig.canvas.draw()


def test_isosurface_axes_order_and_glyphs():
    _, ax = _figure()
    x, y, z = (np.linspace(a,b,n) for a,b,n in [(0,3,9),(-3,1,7),(-1,1,5)])
    X,Y,Z = np.meshgrid(x,y,z)
    v = X + 2*Y + 3*Z
    iso = ax.plot_isosurface(v, coordinates=(x,y,z), level=1.3)
    np.testing.assert_allclose(iso.vertices @ [1,2,3], 1.3, atol=1e-6)
    g = ax.scatter([0, 1], [0, 0], [0, 0], marker="s")
    assert g.mapper.IsA("vtkGlyph3DMapper")
    ax.figure.canvas.draw()


def test_supersampling_softens_edges_without_darkening_transparency():
    fig, ax = _figure()
    vertices = np.array([[-1, -.9, 0], [1, -.65, 0], [-.6, 1, 0]])
    handle = ax.plot_trisurf(*vertices.T, triangles=[[0, 1, 2]], color="red")
    ax.set(xlim=(-1.5,1.5), ylim=(-1.5,1.5), zlim=(-1,1))
    ax.set_axis_off()
    ax.view_init(elev=90, azim=-90)
    assert ax.get_antialiasing() == 2
    ax.set_antialiasing(1)
    fig.canvas.draw()
    native = ax._viewport_frame
    assert set(np.unique(native[...,3])) == {0,255}

    ax.set_antialiasing(4)
    fig.canvas.draw()
    smooth = ax._viewport_frame
    height,width = smooth.shape[:2]
    assert ax.window.GetSize() == (4*width,4*height)
    assert smooth.shape == native.shape
    coverage = smooth[...,3]
    assert np.unique(coverage).size >= 8
    assert np.count_nonzero((coverage > 0) & (coverage < 255)) > 100
    assert ax.pixels(width,height) is smooth

    handle.set_alpha(.5)
    fig.canvas.draw()
    rgba = ax._viewport_frame
    covered = rgba[...,3] > 0
    assert 125 <= rgba[...,3].max() <= 129
    np.testing.assert_array_equal(rgba[covered,:3], np.tile([255,0,0],(covered.sum(),1)))


def test_supersampling_scales_screen_space_strokes_and_restores_properties():
    fig, ax = _figure(antialiasing=3)
    line, = ax.plot([0,1],[0,1],[0,1], linewidth=2.5)
    point = ax.scatter([0,1],[1,0],[0,1], s=49, c="red")
    stroke = line.actor.GetProperty()
    marker = point.actor.GetProperty()
    widths_during_render = []
    ax.window.AddObserver("StartEvent", lambda *_: widths_during_render.append(
        (stroke.GetLineWidth(), marker.GetPointSize())))
    fig.canvas.draw()
    assert (7.5,21.) in widths_during_render
    assert (stroke.GetLineWidth(), marker.GetPointSize()) == (2.5,7.)
    with pytest.raises(ValueError, match="integer from 1 to 4"):
        ax.set_antialiasing(0)


@pytest.mark.parametrize("extents", [(15.36, 18.32, 217.76, 206.72),
                                      (-8.02, 31.77, 177.01, 261.13)])
def test_viewport_rgba_compositing_matches_matplotlib_image(extents):
    from types import SimpleNamespace
    from matplotlib.backends.backend_agg import RendererAgg
    from matplotlib.image import BboxImage
    from matplotlib.transforms import Bbox
    from mpl_depth_style._axes import _Viewport

    box = Bbox.from_extents(*extents)
    w, h = map(round, box.size)
    rgba = np.random.default_rng(7).integers(0, 256, size=(h, w, 4), dtype=np.uint8)
    bounds = (9, 7, w-14, h-11)
    left, bottom, right, top = bounds
    rgba[:bottom] = rgba[top:] = 0
    rgba[:, :left] = rgba[:, right:] = 0
    expected, actual = RendererAgg(240, 220, 100), RendererAgg(240, 220, 100)
    image = BboxImage(box, origin="lower", interpolation="nearest")
    image.set_data(rgba)
    image.draw(expected)
    viewport = _Viewport(SimpleNamespace(bbox=box, _viewport_extent=bounds,
                                         pixels=lambda width, height: rgba))
    viewport._draw_frame(actual)
    reference = np.asarray(expected.buffer_rgba())
    result = np.asarray(actual.buffer_rgba())
    np.testing.assert_array_equal(result[..., 3], reference[..., 3])
    covered = result[..., 3] > 0
    np.testing.assert_allclose(result[covered, :3], reference[covered, :3], atol=1)
