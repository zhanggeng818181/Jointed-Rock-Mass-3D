"""Verify metric reconstruction using a stereo pair with known disparity."""
from pathlib import Path

import cv2
import numpy as np

from jrm3d.io import load_config, save_calibration, write_image
from jrm3d.planes import analyze_file
from jrm3d.reconstruction import reconstruct


def main():
    root = Path(__file__).resolve().parents[1]
    output = root / "outputs" / "synthetic"
    width, height, focal, baseline, shift = 640, 320, 500, 120, 32
    image_size = (width, height)
    intrinsic = np.array([[focal, 0, width / 2], [0, focal, height / 2], [0, 0, 1.]])
    distortion = np.zeros(5)
    rotation = np.eye(3)
    translation = np.array([-float(baseline), 0, 0])
    r1, r2, p1, p2, q, _, _ = cv2.stereoRectify(
        intrinsic, distortion, intrinsic, distortion, image_size, rotation, translation
    )
    calibration = output / "stereo.yaml"
    save_calibration(calibration, dict(image_size=list(image_size), K1=intrinsic,
        K2=intrinsic, D1=distortion, D2=distortion, R1=r1, R2=r2, P1=p1, P2=p2, Q=q))
    texture = np.random.default_rng(42).integers(0, 256, (height, width + shift), np.uint8)
    left, right = output / "left.png", output / "right.png"
    write_image(left, texture[:, :width])
    write_image(right, texture[:, shift:])
    config = load_config(root / "config" / "default.yaml")
    cloud = reconstruct(left, right, calibration, output, config["matching"], config["filter"])
    points = np.asarray(cloud.points)
    expected = focal * baseline / shift
    assert len(points) > 5000, f"Too few points: {len(points)}"
    actual = float(np.median(points[:, 2]))
    assert abs(actual - expected) < 10, (actual, expected)
    planes = analyze_file(output / "rock_mass.ply", output / "planes.csv", **config["planes"])
    assert planes and planes[0]["points"] > len(points) * 0.9
    print(f"{len(points)} points, median Z={actual:.2f} mm (expected {expected:.2f} mm)")


if __name__ == "__main__":
    main()
