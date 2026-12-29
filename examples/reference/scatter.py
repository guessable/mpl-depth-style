"""Draw scatter. Generated from docs/api.md."""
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

    theta = np.linspace(0, 4*np.pi, 56)
    heights = np.linspace(-1, 1, len(theta))
    points = ax.scatter(np.cos(theta), np.sin(theta), heights, s=24, c=heights)
    mpl_depth_style.ax3D_setting(ax)
    fig.colorbar(points, ax=ax)
    return fig


@plt.rc_context()
def save(output):
    existing = set(plt.get_fignums())
    try:
        fig = draw()
        fig.suptitle('scatter', fontfamily="monospace")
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
    parser.add_argument("output", nargs="?", type=Path, default=Path("scatter.png"))
    save(parser.parse_args().output)
