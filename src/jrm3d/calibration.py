from pathlib import Path
import cv2
import numpy as np
from .io import read_image, save_calibration


def _corners(paths, pattern):
    obj = np.zeros((pattern[0] * pattern[1], 3), np.float32)
    obj[:, :2] = np.mgrid[0:pattern[0], 0:pattern[1]].T.reshape(-1, 2)
    image_points, valid, size = [], [], None
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 1e-4)
    for p in paths:
        image = read_image(p)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        size = gray.shape[::-1]
        ok, pts = cv2.findChessboardCorners(gray, pattern)
        if ok:
            pts = cv2.cornerSubPix(gray, pts, (11, 11), (-1, -1), criteria)
            image_points.append(pts)
            valid.append((p, obj.copy()))
    return image_points, valid, size


def calibrate_stereo(left_dir, right_dir, output, pattern=(8, 6), square_size_mm=10.0):
    left = sorted(Path(left_dir).glob("*")); right = sorted(Path(right_dir).glob("*"))
    if len(left) != len(right) or len(left) < 8:
        raise ValueError("左右标定图必须同名序列且至少各 8 张")
    lp, lv, size = _corners(left, pattern); rp, rv, rsize = _corners(right, pattern)
    if size != rsize or len(lp) != len(left) or len(rp) != len(right):
        raise ValueError("存在无法识别棋盘格角点的图像，请检查标定板完整性与清晰度")
    obj = [x[1] * square_size_mm for x in lv]
    _, K1, D1, _, _ = cv2.calibrateCamera(obj, lp, size, None, None)
    _, K2, D2, _, _ = cv2.calibrateCamera(obj, rp, size, None, None)
    flags = cv2.CALIB_FIX_INTRINSIC
    rms, K1, D1, K2, D2, R, T, E, F = cv2.stereoCalibrate(obj, lp, rp, K1, D1, K2, D2, size, flags=flags)
    R1, R2, P1, P2, Q, _, _ = cv2.stereoRectify(K1, D1, K2, D2, size, R, T, alpha=0)
    values = dict(image_size=list(size), rms_px=float(rms), pattern=list(pattern), square_size_mm=square_size_mm,
                  K1=K1, D1=D1, K2=K2, D2=D2, R=R, T=T, E=E, F=F, R1=R1, R2=R2, P1=P1, P2=P2, Q=Q)
    save_calibration(output, values)
    return values

