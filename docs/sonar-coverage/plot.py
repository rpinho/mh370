"""Plot the FE0196 boundary check. Usage: python plot.py auv.tif fe0196.png"""
import sys

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from rasterio.warp import reproject
from rasterio.transform import from_bounds
from shapely.affinity import translate
from shapely.ops import nearest_points
from shapely.plotting import plot_polygon

from replay import Point, UTM, np, project, rasterio, targets


def draw(source, output):
    navy, ocean, teal, orange = "#112D41", "#D6E8F0", "#14736D", "#BE440C"
    members = {name: (Point(*UTM(x, y)), project(g)) for _, name, x, y, g in targets()}
    pin, disk = members["CODEX-M167-FE0196"]
    lane = translate(members["CLAUDE-L1"][1], -pin.x, -pin.y)
    fig, panels = plt.subplots(1, 2, figsize=(11, 6.6))
    fig.subplots_adjust(left=.03, right=.97, bottom=.18, top=.82, wspace=.06)
    fig.text(.03, .923, "U-02   /   Where Fugro Equator recorded FE0196",
             fontsize=18, color=navy, weight="bold")
    for ax, (left, bottom, side, scale, label, title) in zip(panels, [
        (-15000, -11500, 20000, 5000, "5 km", "Southwest end of the L1 lane"),
        (-660, -660, 1320, 250, "250 m", "FE0196 and its 500 m comparison radius"),
    ]):
        right, top = left + side, bottom + side
        visible = np.zeros((1000, 1000), dtype=np.uint8)
        with rasterio.open(source) as ds:
            reproject(rasterio.band(ds, 1), visible, dst_crs="EPSG:32746",
                      dst_transform=from_bounds(left+pin.x, bottom+pin.y, right+pin.x, top+pin.y, 1000, 1000))
        ax.imshow(visible > 0, extent=(left, right, bottom, top), interpolation="nearest",
                  cmap=plt.matplotlib.colors.ListedColormap(["#F5F7F9", ocean]), vmin=0, vmax=1)
        # Suppress sub-metre seams between map fragments in the drawing only.
        plot_polygon(lane.buffer(1).buffer(-1), ax=ax, add_points=False, facecolor="none", edgecolor=teal, linewidth=1.3)
        if side < 2000:
            plot_polygon(translate(disk, -pin.x, -pin.y), ax=ax, add_points=False,
                         facecolor="none", edgecolor=navy, linestyle="--", linewidth=1.4)
            q = nearest_points(Point(0, 0), lane)[1]
            ax.plot([0, q.x], [0, q.y], color=orange, lw=2.2)
            ax.annotate("134 m", (q.x / 2, q.y / 2), xytext=(-40, -42),
                        textcoords="offset points", color=orange, weight="bold",
                        arrowprops={"arrowstyle": "-", "color": orange})
        else:
            for key, offset in [("A", (-47, 7)), ("12062", (10, -12))]:
                pt = members["CODEX-SITE-" + key][0]
                x, y = pt.x-pin.x, pt.y-pin.y
                ax.scatter(x, y, s=32, color=navy, zorder=4)
                ax.annotate("Site " + key, (x, y), xytext=offset, textcoords="offset points",
                            color=navy, weight="bold", bbox=dict(fc="white", ec="none", pad=1))
        ax.scatter(0, 0, s=62, color=orange, edgecolor="white", zorder=5)
        ax.annotate("FE0196", (0, 0), xytext=(10, 5), textcoords="offset points",
                    color=orange, weight="bold", bbox=dict(fc="white", ec="none", pad=1))
        ax.set(xlim=(left, right), ylim=(bottom, top), xticks=[], yticks=[])
        ax.set_title(title, loc="left", fontsize=12, color=navy, weight="bold", pad=9)
        ax.plot([left+.67*side, left+.67*side+scale], [bottom+.06*side]*2, color=navy, lw=3)
        ax.text(.67, .083, label, transform=ax.transAxes, color=navy, weight="bold", size=9)
        ax.text(.12, .91, "N ↑", transform=ax.transAxes, ha="right", color=navy, weight="bold")
        for sp in ax.spines.values():
            sp.set_color("#B2C4CE")
    fig.legend(handles=[Patch(fc=ocean, label="Visible AUV mosaic"), Patch(fc="#F5F7F9", ec="#BCC6CA", label="Zero value"),
                        Line2D([], [], color=teal, label="Study 28 L1 boundary"),
                        Line2D([], [], color=navy, ls="--", label="Comparison circle")],
               loc="lower left", bbox_to_anchor=(.02, .081), frameon=False, ncol=4, fontsize=10)
    fig.text(.03, .043, "Geoscience Australia  •  Phase 2 AUV display, 5 m  |  WGS84 / UTM 46S  |  No line acceptance inferred",
             color=navy, size=9)
    fig.savefig(output, dpi=160)


if __name__ == "__main__":
    draw(*sys.argv[1:])
