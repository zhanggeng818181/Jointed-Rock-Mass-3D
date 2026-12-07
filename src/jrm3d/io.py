from pathlib import Path
import cv2
import numpy as np
import yaml


def load_config(path: str | Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def read_image(path: str | Path) -> np.ndarray:
    data = np.fromfile(str(path), dtype=np.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"无法读取图像: {path}")
    return image


def write_image(path: str | Path, image: np.ndarray) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, data = cv2.imencode(path.suffix or ".png", image)
    if not ok:
        raise ValueError(f"无法编码图像: {path}")
    data.tofile(str(path))


def split_stereo(image: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    h, w = image.shape[:2]
    if w % 2:
        raise ValueError("双目合成图宽度必须为偶数")
    return image[:, : w // 2].copy(), image[:, w // 2 :].copy()


def save_calibration(path: str | Path, values: dict) -> None:
    serializable = {k: np.asarray(v).tolist() if isinstance(v, np.ndarray) else v for k, v in values.items()}
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(serializable, f, allow_unicode=True, sort_keys=False)


def load_calibration(path: str | Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    for key in ("K1", "D1", "K2", "D2", "R", "T", "E", "F", "R1", "R2", "P1", "P2", "Q"):
        if key in raw:
            raw[key] = np.asarray(raw[key], dtype=np.float64)
    return raw

