# Styles and plot handles

Importing `mpl_depth_style` registers the `vtk3d` projection and leaves Matplotlib's style unchanged. Use either helper independently.

| To change | Call | Scope |
| --- | --- | --- |
| Fonts, series colors, 2D grid, legend and export settings | [`plot_rc()`](#plot_rc) before creating the figure | Matplotlib `rcParams` |
| Camera, proportions, panes and projected ticks | [`ax3D_setting(ax)`](#ax3d_setting) after plotting | One `3d` or `vtk3d` subplot |

To use a different base font size for a single figure, set `font.size` before calling `plot_rc`. Save the figure inside the context so the renderer can resolve the same fonts and export settings.

```python
import matplotlib.pyplot as plt
import mpl_depth_style

with plt.rc_context({"font.size": 12}):
    mpl_depth_style.plot_rc(grid=True)
    fig, ax = plt.subplots()
    ax.plot([0, 1, 2], [0, 1, 0])
    ax.set(xlabel="Time", ylabel="Amplitude", title=r"Signal $u(t)$")
    fig.savefig("signal.png")
```

## Run the examples

Run the shared setup, then run the code under the method you want to try.

```python
import matplotlib.pyplot as plt
import numpy as np
import mpl_depth_style

t = np.linspace(-1, 1, 41)
x, y = np.meshgrid(t, t)
z = .55 * np.cos(2*x) * np.sin(2*y)
```

## Style helpers

### `plot_rc`

```text
mpl_depth_style.plot_rc(grid=False, tick_direction=None, tick_right=None, tick_top=None,
                        save_dpi=300, save_bbox="tight", save_pad_inches=0.05,
                        font_family="serif", font_serif=("Arial", "Helvetica", "DejaVu Sans"),
                        *, style="default")
```

Use `plot_rc()` for the default style or `plot_rc(style="classic")` for a light theme with fine strokes, inward ticks and a seven-color cycle ending in magenta. Call it before creating the figure. Pass `grid=True` to show the 2D grid with either preset.

| Element | `"default"` | `"classic"` |
| --- | --- | --- |
| Series colors | Dark blue, rose, teal, ochre, purple, green, gray | Blue, orange, gold, violet, green, cyan, magenta |
| Figure background | Active settings | Light gray on screen, white on export |
| Titles and annotations | Active text color | Dark gray (`#212121`) |
| Matplotlib curves, spines, ticks and legend frames | Active line widths | 0.5 pt |
| Automatic 2D limits | Active margins and locator | Rounded to major ticks without extra margins |
| 2D ticks | Outward, bottom and left | Inward, all four sides |
| 2D tick labels | Bottom and left | Bottom and left |
| Colorbar tick labels | Active tick size | 90% of the base font size in pyplot figures |
| 2D major grid | Gray, 0.5 pt, 20% opacity | Dark gray, 0.5 pt, 15% opacity |
| 2D minor grid, when enabled | Active settings | Dotted, 0.5 pt, 25% opacity |

Both presets use the [my-mpl-style](https://github.com/guessable/my-mpl-style#plot_rc) font families and Computer Modern math. At the default 10 pt base size, axes titles and labels are 11 pt and legends are 9 pt. Axes and figure titles are bold. Legends have square corners and appear in the upper right. The classic preset uses 30 pt legend samples at the default font size. VTK geometry uses its own [pixel widths](api.md#common-style-options).

The classic canvas is `#F5F5F5` around white 2D axes. Use `fig.savefig("plot.png", facecolor=fig.get_facecolor())` to include the screen background in the file. A custom canvas color, export color or stroke width takes precedence over the preset. Both presets keep the active scalar colormap and spine visibility. Explicit axis limits take precedence over autoscaling.

In pyplot figures, bold axes titles and figure titles use a thin stroke on the original MathText outlines. For example, `ax.set_title(r"Case 2, $\alpha_1=0.5$")` uses Computer Modern math, including the italic Greek letter and the upright numbers. Title formulas follow the configured math font. Stroked titles export as vector paths in PDF and SVG.

The default cycle uses [Paul Tol's dark palette](https://sronpersonalpages.nl/~pault/) with the sequence `#4477BB`, `#CC4466`, `#117788`, `#775500`, `#882288`, `#228833`, `#444444`. The classic cycle uses floating-point RGB values corresponding to `#1171BE`, `#DD5400`, `#EDB120`, `#8516D1`, `#3BAA32`, `#2FBEEF`, `#D1048B` in 8-bit color.

Colorbars use the preset's tick direction. Matplotlib places their ticks according to orientation. For an orthographic camera, transparent panes and outward projected ticks, call [`ax3D_setting`](#ax3d_setting) on a `3d` or `vtk3d` subplot.

**Parameters**

- **`grid`** (bool, default `False`)

  Show the 2D grid. Matplotlib selects major ticks on both axes by default. The `grid.major.linewidth` and `grid.major.alpha` settings also apply when you enable the grid later with `ax.grid(True)`.

- **`tick_direction`** (`"in"`, `"out"` or `None`, default `None`)

  Direction of tick marks on 2D axes and colorbars. `None` selects the preset's direction. For example, `plot_rc(style="classic", tick_direction="out")` keeps the fine strokes and points the ticks outward.

- **`tick_right`** (bool or `None`, default `None`)

  Show both tick marks and labels on the right Y spine with `True`, or hide both with `False`. With `None`, the classic style shows marks only and the default style hides both.

- **`tick_top`** (bool or `None`, default `None`)

  Control the top X spine independently using the same choices as `tick_right`.

- **`save_dpi`** (float, default `300`)

  Default output resolution in dots per inch.

- **`save_bbox`** (`"tight"` or `"standard"`, default `"tight"`)

  Use `"tight"` to crop to the plotted artists, or `"standard"` to export the whole figure canvas.

- **`save_pad_inches`** (float, default `0.05`)

  Padding in inches around a tight export.

- **`font_family`** (str, default `"serif"`)

  Matplotlib font family passed to my-mpl-style.

- **`font_serif`** (sequence of str, default `("Arial", "Helvetica", "DejaVu Sans")`)

  Font candidates used when the font family is serif.

- **`style`** (`"default"` or `"classic"`, keyword-only, default `"default"`)

  Select the series colors, stroke widths, 2D ticks and grid appearance shown above. Omitting `style` is equivalent to passing `style="default"`.

**Returns**

`None`. The function updates Matplotlib's `rcParams`. Use `with plt.rc_context():` to limit the style to one figure.

**Raises**

- **`ValueError`**

  If the style or tick direction is unknown.

**Examples**

Each column shows the screen background of its preset. The curves and solid surfaces use the series cycle. The filled contours use the same data and scalar colormap in both columns.

```python
mpl_depth_style.plot_rc()
fig = plt.figure(figsize=(11.6, 6.6), layout="constrained")
fig.get_layout_engine().set(w_pad=.12, h_pad=.09)
for panel, style in zip(fig.subfigures(1, 2, wspace=.035), ("default", "classic")):
    with plt.rc_context():
        mpl_depth_style.plot_rc(style=style, grid=True)
        panel.set_facecolor(plt.rcParams["figure.facecolor"])
        cells = panel.add_gridspec(2, 2, height_ratios=[1, 1.15], hspace=.1, wspace=.2)
        curves = panel.add_subplot(cells[0, :])
        for i in range(7):
            curves.plot(t, i + .35 * np.cos(4 * t + i * .6))
        curves.set(ylim=(-1, 7), xlabel="Time", ylabel="Amplitude",
                   title=f'style="{style}"')

        contours = panel.add_subplot(cells[1, 0])
        filled = contours.contourf(x, y, z, levels=12)
        contours.set(xlabel="x", ylabel="y", aspect="equal", title="Filled contours")
        panel.colorbar(filled, ax=contours, location="bottom", shrink=.85, ticks=[-.5, 0, .5])

        ax = panel.add_subplot(cells[1, 1], projection="vtk3d")
        ax.plot_surface(x, y, z)
        mpl_depth_style.ax3D_setting(ax, (-1, 1), (-1, 1), (-.6, .6),
                                     xticks=[-1, 0, 1], yticks=[-1, 0, 1], zticks=[-.5, 0, .5])
        ax.set(xlabel="x", ylabel="y", title=r"Surface $|z| \leq 0.55$")
        ax.set_zlabel("z", labelpad=-2)
```

<img src="gallery/reference/plot_rc.png" width="950" alt="Default and classic styles compared on seven curves, filled contours with colorbars and 3D surfaces">

[Source code](../examples/reference/plot_rc.py).

### `ax3D_setting`

```text
mpl_depth_style.ax3D_setting(ax=None, xlim=None, ylim=None, zlim=None, *,
                     xticks=None, yticks=None, zticks=None, aspect="equal",
                     box_aspect=None, xticks_pad=-5, yticks_pad=-5,
                     zticks_pad=0, box_on=False, xtick_length=0.025,
                     ytick_length=0.025, ztick_length=0.025, grid=None)
```

Use an orthographic view at elevation 30° and azimuth −127.5°. The three back panes have transparent faces and gray outlines. With the classic preset, the 3D axes background is transparent unless a custom color is set. The axes, outlines, ticks, and grid lines default to 0.5 pt and respect custom widths. Grid opacity is 15%. Outward ticks are 2.5% as long as the longest projected axis.

Tick labels and scientific notation offsets use the current base font size. Axis labels are 10% larger. Both use regular weight. At the default base size, this gives 10 pt ticks and 11 pt labels. Grid lines follow the axis color and retain the current line style. [Projected ticks in my-mpl-style](https://github.com/guessable/my-mpl-style#3d-axes)

**Parameters**

- **`ax`** (`Axes3D` or `None`, default `None`)

  The `3d` or `vtk3d` subplot to style. Omit it to use the current pyplot axes, which must already be three-dimensional.

- **`xlim`, `ylim`, `zlim`** (two finite floats or `None`, default `None`)

  Axis bounds in data units. A pair sets manual limits. `None` uses the axis's current limits and preserves its autoscaling mode.

- **`xticks`, `yticks`, `zticks`** (one-dimensional array or `None`, default `None`)

  Tick locations in data units. `None` keeps the current locator. An empty sequence hides the ticks for that axis.

- **`aspect`** (`"auto"` or `"equal"`, default `"equal"`)

  `"equal"` gives each data unit the same display length in all three directions. `"auto"` uses the axes box proportions. Use `aspect="auto", box_aspect=(1, 1, 1)` for a cubic plot box.

- **`box_aspect`** (three positive floats or `None`, default `None`)

  Display-length ratios of the X, Y, and Z box edges. A triple overrides the box proportions set by `aspect`.

- **`xticks_pad`, `yticks_pad`** (float, default `-5`)

  Padding in points for the X and Y tick labels.

- **`zticks_pad`** (float, default `0`)

  Extra padding for Z tick labels beyond the 2-point gap from the tick endpoint. The total gap is clamped at zero.

- **`box_on`** (bool, default `False`)

  Draw the back pane outlines in gray by default. Use `True` to match their color to the axis lines.

- **`xtick_length`, `ytick_length`, `ztick_length`** (float, default `0.025`)

  Non-negative lengths of outward tick marks as fractions of the longest projected axis. Lengths adjust to the view and figure size. A length of `0` hides the marks while keeping their labels.

- **`grid`** (bool or `None`, default `None`)

  Set the 3D grid visibility for this subplot. Pass `True` to show it, `False` to hide it, or `None` to keep its current visibility.

**Returns**

`None`. The selected axes is modified in place.

**Examples**

```python
fig, (native, styled) = plt.subplots(1, 2, figsize=(8.2, 4.05), layout="constrained",
                                     subplot_kw={"projection": "vtk3d"})
fig.get_layout_engine().set(w_pad=.17, h_pad=.18, wspace=.12)
for ax in (native, styled):
    ax.plot_surface(x, y, z, cmap=plt.get_cmap())
    ax.set(xlabel="x", ylabel="y", zlabel="z")
native.set_title("Matplotlib defaults")
mpl_depth_style.ax3D_setting(styled)
styled.set_title("Styled axes")
```

<img src="gallery/reference/ax3D_setting.png" width="700" alt="The same surface with Matplotlib defaults and with ax3D_setting applied">

[Source code](../examples/reference/ax3D_setting.py).

## Axes and export

Use Matplotlib methods such as `ax.set()`, `ax.view_init()`, `ax.set_aspect("equal")`, or `ax.legend()` on the `vtk3d` projection. For a scalar plot, pass its return value to `fig.colorbar(handle, ax=ax)`.

The projection keyword `antialiasing` is an integer supersampling factor from 1 through 4. The default is 2. Increasing it can smooth geometry edges and raises render time and memory use. [Export and cleanup](examples.md#export-and-cleanup)

## Graphic

The plotting methods return `Graphic` handles. `plot` returns a list because one call can draw multiple series or include marker handles.

| Operation | Handle interface |
| --- | --- |
| Inspect geometry | `vertices` and `faces` return copies of the coordinates and zero-based indices. |
| Update a regular surface | `set_heights(z)` takes an array of the same shape as the retained grid. Height colors follow the geometry if `values` was omitted. |
| Update colors | `set_values(values)` accepts scalars or RGB(A) rows matching the original point or cell association. |
| Adjust scalar mapping | `set_cmap(cmap)`, `set_norm(norm)`, and `set_clim(vmin, vmax)` update the mapping and attached colorbars. |
| Change appearance | `set(color=...)`, `set_alpha(alpha)`, or `set_visible(visible)` update the artist. |
| Remove a plot | `remove()` detaches the artist from the axes and releases it from the VTK scene. |

See the [common style options](api.md#common-style-options) for colors, opacity, and lighting.
