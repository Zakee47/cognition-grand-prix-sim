"""Build F1TENTH maps from TUM-format circuit surveys."""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
import yaml

from simulation.grand_prix.runoff import WIDTH_SCALE

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "src/simulation/tracks"

DISTANCE_SCALE = 0.08
RESOLUTION = 0.05
VERGE_M = 0.30
SPIELBERG_WIDTH_M = 12.5


def read_survey(source: Path) -> np.ndarray:
    rows = np.loadtxt(source, delimiter=",", ndmin=2)
    if rows.shape[0] < 3 or rows.shape[1] != 4 or not np.isfinite(rows).all() or np.any(rows[:, 2:] <= 0):
        raise ValueError("survey must contain at least three finite x,y,right-width,left-width rows with positive widths")
    rows[:, :2] = (rows[:, :2] - rows[0, :2]) * DISTANCE_SCALE
    rows[:, 2:] *= WIDTH_SCALE
    points = np.round(rows[:, :2], 6)
    if np.any(np.all(points == np.roll(points, -1, axis=0), axis=1)):
        raise ValueError("survey contains duplicate consecutive points")
    return rows


def write_map(directory: Path, rows: np.ndarray, *, fmt: str | tuple[str, ...] = "%.6f") -> None:
    name = directory.name
    points = rows[:, :2]
    tangents = np.roll(points, -1, axis=0) - np.roll(points, 1, axis=0)
    normals = np.column_stack((-tangents[:, 1], tangents[:, 0]))
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    right = points - normals * (rows[:, 2:3] + VERGE_M)
    left = points + normals * (rows[:, 3:4] + VERGE_M)
    bounds = np.concatenate((right, left))
    origin = (np.floor(bounds.min(axis=0) / RESOLUTION) - 20) * RESOLUTION
    width, height = (np.ceil((bounds.max(axis=0) - origin) / RESOLUTION) + 21).astype(int)
    road = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(road)

    def pixels(edge):
        x, y = np.rint((edge - origin) / RESOLUTION).astype(int).T
        return list(zip(x.tolist(), (height - 1 - y).tolist()))

    inner, outer = pixels(right), pixels(left)
    for i in range(len(points)):
        j = (i + 1) % len(points)
        draw.polygon([inner[i], outer[i], outer[j], inner[j]], fill=255)

    directory.mkdir(exist_ok=True)
    road.save(directory / f"{name}.png", optimize=True)
    (directory / f"{name}.yaml").write_text(
        yaml.safe_dump({"image": f"{name}.png"})
        + f"resolution: {RESOLUTION}\norigin: [{origin[0]:.2f}, {origin[1]:.2f}, 0.0]\n"
        "negate: 0\noccupied_thresh: 0.45\nfree_thresh: 0.196\n",
        encoding="utf-8",
    )
    np.savetxt(
        directory / f"{name}_centerline.csv", rows, delimiter=",", fmt=fmt,
        header="x_m,y_m,w_tr_right_m,w_tr_left_m",
    )


def build(source: Path, out: Path) -> None:
    write_map(out / source.stem, read_survey(source))


def build_spielberg(source: Path, out: Path) -> None:
    points = np.loadtxt(source, delimiter=",")
    widths = np.full((len(points), 2), SPIELBERG_WIDTH_M * WIDTH_SCALE / 2.0)
    write_map(out / "Spielberg", np.column_stack((points, widths)),
              fmt=("%.17g", "%.17g", "%.6f", "%.6f"))



if __name__ == "__main__":
    for name in ("Silverstone", "Spa", "Zandvoort"):
        build(ROOT / f"{name}.csv", OUT)
    build_spielberg(ROOT / "Spielberg_centerline.csv", OUT)
