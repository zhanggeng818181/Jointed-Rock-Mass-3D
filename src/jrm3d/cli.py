import argparse
from pathlib import Path
from .io import load_config, read_image, write_image, split_stereo
from .calibration import calibrate_stereo
from .reconstruction import reconstruct
from .planes import analyze_file


def parser():
    p = argparse.ArgumentParser(prog="jrm3d", description="节理岩体双目三维重建")
    p.add_argument("--config", default=str(Path(__file__).parents[2] / "config" / "default.yaml"))
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("split"); s.add_argument("image"); s.add_argument("output")
    c = sub.add_parser("calibrate"); c.add_argument("left_dir"); c.add_argument("right_dir"); c.add_argument("output")
    r = sub.add_parser("reconstruct"); r.add_argument("left"); r.add_argument("right"); r.add_argument("calibration"); r.add_argument("output")
    a = sub.add_parser("analyze"); a.add_argument("cloud"); a.add_argument("output_csv")
    return p


def main():
    args = parser().parse_args(); cfg = load_config(args.config)
    if args.cmd == "split":
        left, right = split_stereo(read_image(args.image)); out = Path(args.output)
        write_image(out / "left.png", left); write_image(out / "right.png", right)
    elif args.cmd == "calibrate":
        c = cfg["camera"]; result = calibrate_stereo(args.left_dir, args.right_dir, args.output, tuple(c["checkerboard_inner_corners"]), c["square_size_mm"])
        print(f"标定 RMS: {result['rms_px']:.4f} px")
    elif args.cmd == "reconstruct":
        cloud = reconstruct(args.left, args.right, args.calibration, args.output, cfg["matching"], cfg["filter"])
        print(f"输出点数: {len(cloud.points)}")
    elif args.cmd == "analyze":
        rows = analyze_file(args.cloud, args.output_csv, **cfg["planes"]); print(f"识别结构面: {len(rows)}")


if __name__ == "__main__": main()

