"""Stopping potential versus frequency for zinc in the photoelectric effect.

Uses Einstein's photoelectric equation and an illustrative set of data points.
Function calls and variable assignments remain on single physical lines.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams
from matplotlib.colors import LinearSegmentedColormap
from scipy.constants import h, e, c
from pathlib import Path

fs_xl = "x-large"
fs_l = "large"
fs = fs_l
ms = 8
lw = 2

rcParams.update({'font.size': 12})
rcParams.update({'mathtext.fontset': 'cm'})
rcParams.update({'svg.fonttype': 'none', 'xtick.labelsize': fs, 'ytick.labelsize': fs})

INK = "#202938"
MUTED = "#7A818C"
GRID = "#BCE4EF"
LINE = "#C82525"
POINT_FACE = "white"
THRESHOLD = "#555555"

phi_eV = 4.3
h_over_e = h / e
f0 = phi_eV / h_over_e

x_min = 0.0
x_max = 15.0
y_min = -5.0
y_max = 2.2

f_visible_min = c / (750e-9) / 1.0e14
f_visible_max = c / (380e-9) / 1.0e14

def stopping_voltage(f14):
    f_hz = np.asarray(f14, dtype=float) * 1.0e14
    return h_over_e * f_hz - phi_eV

def visible_band(ax):
    palette = ["#ED6A69", "#F2A16C", "#D0C86E", "#50B997", "#4C9DCB", "#6C6DDE", "#7656B8"]
    cmap = LinearSegmentedColormap.from_list("visible_spectrum", palette, N=512)
    gradient = np.tile(np.linspace(0, 1, 512), (2, 1))
    ax.imshow(gradient, extent=(f_visible_min, f_visible_max, y_min, y_max), origin="lower", cmap=cmap, alpha=0.22, aspect="auto", interpolation="bilinear", zorder=0)

def render():
    fig, ax = plt.subplots(figsize=(10.8, 6.6), dpi=250)
    fig.subplots_adjust(left=0.12, right=0.98, bottom=0.16, top=0.98)
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    ax.minorticks_on()
    ax.tick_params(which='minor',axis='both', direction='out',length = 4.0, width = 3.0)

    ax.set_xticks(np.arange(2, 15.1, 2))
    ax.set_yticks(np.arange(-4, 2.1, 1))
    ax.set_axisbelow(True)
    ax.grid(color=GRID, linewidth=0.75)
    visible_band(ax)

    f0_14 = f0 / 1.0e14
    f_line = np.linspace(f0_14, x_max, 500)
    f_dash = np.linspace(0.0, f0_14, 400)
    ax.plot(f_line, stopping_voltage(f_line), color=LINE, linewidth=lw, zorder=3)
    ax.plot(f_dash, stopping_voltage(f_dash), color=LINE, linewidth=lw, linestyle="--", alpha=0.75, zorder=2)

    f_pts = np.array([11.0, 11.5, 12.5, 13.5, 14.3])
    v_pts = stopping_voltage(f_pts)
    ax.plot(f_pts, v_pts, linestyle="none", marker="o", markersize=ms, markerfacecolor=POINT_FACE, markeredgecolor=LINE, markeredgewidth=1.8, zorder=4)

    ax.axvline(f0_14, color=THRESHOLD, linewidth=1.5, linestyle=":", zorder=1)

    ax.text(2.7, 1.92, "INFRARED", color=MUTED, fontsize=fs_xl, fontweight="bold", ha="center", va="center", alpha=0.98)
    ax.text((f_visible_min + f_visible_max) / 2.0, 1.92, "VISIBLE", color=MUTED, fontsize=fs_xl, fontweight="bold", ha="center", va="center", alpha=0.98)
    ax.text(11.9, 1.92, "ULTRAVIOLET", color=MUTED, fontsize=fs_xl, fontweight="bold", ha="center", va="center", alpha=0.98)

    ax.text(14.35, 2.02, "Zn", fontsize=fs_xl, color=LINE, fontweight="bold", ha="left", va="bottom")
    ax.annotate(r"$V_s=\dfrac{h}{e}f-\dfrac{\phi}{e}$", xy=(11.8, float(stopping_voltage(11.8))), xytext=(11.2, 1.5), fontsize=fs_xl, color=LINE, ha="left", va="center", arrowprops={"arrowstyle": "->", "color": LINE, "lw": lw, "shrinkA": 5, "shrinkB": 5}, zorder=6)
    ax.annotate("Threshold frequency\n $f_0=10.4\\times10^{14}\\ \\mathrm{Hz}$", xy=(f0_14, 0.0), xytext=(10.9, -0.9), fontsize=fs_l, color=INK, ha="left", va="center", arrowprops={"arrowstyle": "->", "color": THRESHOLD, "lw": lw, "shrinkA": 4, "shrinkB": 2}, zorder=6)
    #ax.text(f0_14, -1.30, r"$10.4$", fontsize=fs_l, color=INK, ha="center", va="top")
    ax.annotate("Extrapolated intercept\n $-\\phi/e = -4.3\\ \\mathrm{V}$", xy=(0.0, -4.3), xytext=(2.4, -4.3), fontsize=fs_l, color=INK, ha="left", va="center", arrowprops={"arrowstyle": "->", "color": LINE, "lw": lw, "shrinkA": 4, "shrinkB": 0}, zorder=6)
    #ax.text(0.16, -4.34, r"$-4.3\ \mathrm{V}$", fontsize=fs_l, color=INK, ha="left", va="top")

    ax.set_xlabel(r"Frequency, $f$  $(10^{14}\ \mathrm{Hz})$", fontsize=fs_xl, color=INK, labelpad=10)
    ax.set_ylabel(r"Stopping potential, $V_s$  (V)", fontsize=fs_xl, color=INK, labelpad=12)
    ax.spines["bottom"].set_position(("data", 0.0))
    ax.xaxis.set_ticks_position("bottom")
    ax.xaxis.set_label_coords(0.5, -0.09)
    ax.tick_params(which="major", axis="x", direction="out", length=6.0, width=4.0, labelsize=fs, colors=INK)
    ax.tick_params(which="major", axis="y", direction="out", length=6.0, width=4.0, labelsize=fs, colors=INK)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(INK)
    ax.spines["bottom"].set_color(INK)
    ax.spines["left"].set_linewidth(1.25 * lw)
    ax.spines["bottom"].set_linewidth(1.25 * lw)

    fig.savefig(Path(__file__).resolve().parents[2] / "Chapter_3/PhotoelectricStoppingPotential_Zn.png", dpi=300, bbox_inches="tight", facecolor="white")

    plt.close(fig)

if __name__ == '__main__':
    render()
