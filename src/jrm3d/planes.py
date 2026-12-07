import csv
from pathlib import Path
import numpy as np
import open3d as o3d


def orientation(normal):
    n = np.asarray(normal, float); n /= np.linalg.norm(n)
    if n[2] < 0: n = -n
    dip = np.degrees(np.arccos(np.clip(n[2], -1, 1)))
    dip_direction = (np.degrees(np.arctan2(n[0], n[1])) + 180.0) % 360.0
    strike = (dip_direction - 90.0) % 360.0
    return strike, dip, dip_direction


def extract_planes(cloud, output_csv, distance_threshold_mm=8.0, min_points=500, max_planes=12):
    work = cloud; rows = []
    for idx in range(max_planes):
        if len(work.points) < min_points: break
        model, ids = work.segment_plane(distance_threshold_mm, 3, 1500)
        if len(ids) < min_points: break
        a, b, c, d = model; strike, dip, direction = orientation((a, b, c))
        rows.append(dict(id=idx + 1, points=len(ids), a=a, b=b, c=c, d=d,
                         strike_deg=strike, dip_deg=dip, dip_direction_deg=direction))
        work = work.select_by_index(ids, invert=True)
    Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(output_csv, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys() if rows else ["id", "points"]); writer.writeheader(); writer.writerows(rows)
    return rows


def analyze_file(path, output_csv, **kwargs):
    cloud = o3d.io.read_point_cloud(str(path))
    if not cloud.has_points(): raise ValueError("点云为空")
    return extract_planes(cloud, output_csv, **kwargs)

