"""Draw plot_rc. Generated from docs/scene.md."""
from argparse import ArgumentParser
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import mpl_depth_style


def draw():
    t = np.linspace(-1, 1, 41)
    x, y = np.meshgrid(t, t)
    z = .55 * np.cos(2*x) * np.sin(2*y)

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
    return fig


@plt.rc_context()
def save(output):
    existing = set(plt.get_fignums())
    try:
        fig = draw()
        fig.suptitle('plot_rc', fontfamily="monospace")
        fig.savefig(output, dpi=140)
    finally:
        for number in set(plt.get_fignums()) - existing:
            fig = plt.figure(number)
            for ax in fig.axes:
                if isinstance(ax, mpl_depth_style.VtkAxes):
                    ax.remove()
            plt.close(fig)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=Path("plot_rc.png"))
    save(parser.parse_args().output)
