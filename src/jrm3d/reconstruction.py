from pathlib import Path
import cv2
import numpy as np
import open3d as o3d
from .io import read_image, write_image, load_calibration


def rectify(left, right, c):
    size = tuple(c["image_size"])
    maps = [cv2.initUndistortRectifyMap(c[k], c[d], c[r], c[p], size, cv2.CV_32FC1)
            for k, d, r, p in (("K1", "D1", "R1", "P1"), ("K2", "D2", "R2", "P2"))]
    return cv2.remap(left, *maps[0], cv2.INTER_LINEAR), cv2.remap(right, *maps[1], cv2.INTER_LINEAR)


def disparity(left, right, cfg):
    g1 = cv2.cvtColor(left, cv2.COLOR_BGR2GRAY); g2 = cv2.cvtColor(right, cv2.COLOR_BGR2GRAY)
    block = int(cfg["block_size"]); num = int(cfg["num_disparities"])
    if num % 16: num = (num // 16 + 1) * 16
    matcher = cv2.StereoSGBM_create(minDisparity=int(cfg["min_disparity"]), numDisparities=num,
        blockSize=block, P1=8 * 3 * block**2, P2=32 * 3 * block**2,
        uniquenessRatio=int(cfg["uniqueness_ratio"]), speckleWindowSize=int(cfg["speckle_window_size"]),
        speckleRange=int(cfg["speckle_range"]), disp12MaxDiff=int(cfg["disp12_max_diff"]), mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY)
    return matcher.compute(g1, g2).astype(np.float32) / 16.0


def reconstruct(left_path, right_path, calibration_path, output_dir, cfg, filt):
    c = load_calibration(calibration_path); left, right = read_image(left_path), read_image(right_path)
    left, right = rectify(left, right, c); disp = disparity(left, right, cfg)
    xyz = cv2.reprojectImageTo3D(disp, c["Q"])
    mask = (disp > max(0, cfg["min_disparity"])) & np.isfinite(xyz).all(axis=2)
    z = xyz[:, :, 2]; mask &= (z >= filt["min_depth_mm"]) & (z <= filt["max_depth_mm"])
    points = xyz[mask]; colors = cv2.cvtColor(left, cv2.COLOR_BGR2RGB)[mask] / 255.0
    cloud = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(points)); cloud.colors = o3d.utility.Vector3dVector(colors)
    cloud = cloud.voxel_down_sample(float(filt["voxel_size_mm"]))
    cloud, _ = cloud.remove_statistical_outlier(int(filt["statistical_neighbors"]), float(filt["statistical_std_ratio"]))
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    o3d.io.write_point_cloud(str(out / "rock_mass.ply"), cloud)
    write_image(out / "rectified_left.png", left)
    view = cv2.normalize(disp, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    write_image(out / "disparity.png", cv2.applyColorMap(view, cv2.COLORMAP_TURBO))
    return cloud

