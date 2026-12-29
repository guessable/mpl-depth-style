"""Draw plot_surface. Generated from docs/api.md."""
from argparse import ArgumentParser
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import mpl_depth_style


def draw():
    mpl_depth_style.plot_rc()
    fig, ax = plt.subplots(figsize=(4.25, 3.55), layout="constrained",
                           subplot_kw={"projection": "vtk3d"})

    t = np.linspace(-2, 2, 61)
    x, y = np.meshgrid(t, t)
    z = np.exp(x * np.sin(y))
    surface = ax.plot_surface(t, t, z, cmap=plt.get_cmap(), vmin=0, vmax=8)
    fig.colorbar(surface, ax=ax)
    surface.set_heights(z + .2)
    mpl_depth_style.ax3D_setting(ax)
    return fig


@plt.rc_context()
def save(output):
    existing = set(plt.get_fignums())
    try:
        fig = draw()
        fig.suptitle('plot_surface', fontfamily="monospace")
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
    parser.add_argument("output", nargs="?", type=Path, default=Path("plot_surface.png"))
    save(parser.parse_args().output)
