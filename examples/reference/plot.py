"""Draw plot. Generated from docs/api.md."""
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

    theta = np.linspace(0, 4*np.pi, 140)
    line, = ax.plot(np.cos(theta), np.sin(theta), np.linspace(-1, 1, len(theta)),
                    linewidth=2, label="helix")
    mpl_depth_style.ax3D_setting(ax)
    ax.legend(loc="upper left")
    return fig


@plt.rc_context()
def save(output):
    existing = set(plt.get_fignums())
    try:
        fig = draw()
        fig.suptitle('plot', fontfamily="monospace")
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
    parser.add_argument("output", nargs="?", type=Path, default=Path("plot.png"))
    save(parser.parse_args().output)
