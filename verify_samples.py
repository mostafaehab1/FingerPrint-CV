from pathlib import Path

from fingerprint_cv.image_io import save_bmp, save_pgm
from fingerprint_cv.pipeline import run_pipeline


def main() -> None:
    sample_dir = Path("assets/samples")
    output_dir = Path("artifacts")
    output_dir.mkdir(exist_ok=True)

    for path in sorted(sample_dir.glob("*.bmp")):
        result = run_pipeline(str(path))
        print(
            f"{path.name}: threshold={result.threshold}, "
            f"endings={result.endings_count}, bifurcations={result.bifurcations_count}"
        )
        stem = path.stem
        save_pgm(output_dir / f"{stem}_enhanced.pgm", result.enhanced)
        save_pgm(output_dir / f"{stem}_edges.pgm", result.edges)
        save_pgm(output_dir / f"{stem}_binary.pgm", result.binary)
        save_pgm(output_dir / f"{stem}_skeleton.pgm", result.skeleton)
        save_bmp(output_dir / f"{stem}_final.bmp", result.final_overlay)


if __name__ == "__main__":
    main()

