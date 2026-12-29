"""Draw ax3D_setting. Generated from docs/scene.md."""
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

    fig, (native, styled) = plt.subplots(1, 2, figsize=(8.2, 4.05), layout="constrained",
                                         subplot_kw={"projection": "vtk3d"})
    fig.get_layout_engine().set(w_pad=.17, h_pad=.18, wspace=.12)
    for ax in (native, styled):
        ax.plot_surface(x, y, z, cmap=plt.get_cmap())
        ax.set(xlabel="x", ylabel="y", zlabel="z")
    native.set_title("Matplotlib defaults")
    mpl_depth_style.ax3D_setting(styled)
    styled.set_title("Styled axes")
    return fig


@plt.rc_context()
def save(output):
    existing = set(plt.get_fignums())
    try:
        fig = draw()
        fig.suptitle('ax3D_setting', fontfamily="monospace")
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
    parser.add_argument("output", nargs="?", type=Path, default=Path("ax3D_setting.png"))
    save(parser.parse_args().output)
