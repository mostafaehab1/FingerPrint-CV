"""High-level fingerprint enhancement pipeline."""

from __future__ import annotations

from dataclasses import dataclass

from .image_io import load_bmp, rgb_to_grayscale
from .processing import (
    binary_to_gray,
    contrast_stretch,
    detect_feature_points,
    foreground_mask,
    iterative_threshold,
    majority_filter,
    mean_filter,
    overlay_points,
    remove_small_components,
    sobel_edges,
    threshold_binary,
    zhang_suen_thinning,
)


@dataclass
class PipelineResult:
    original_gray: list[list[int]]
    smoothed: list[list[int]]
    enhanced: list[list[int]]
    edges: list[list[int]]
    binary: list[list[int]]
    skeleton: list[list[int]]
    final_overlay: list[list[tuple[int, int, int]]]
    threshold: int
    endings_count: int
    bifurcations_count: int


def run_pipeline(path: str, threshold_override: int | None = None) -> PipelineResult:
    rgb = load_bmp(path)
    gray = rgb_to_grayscale(rgb)
    smoothed = mean_filter(gray, kernel_size=3)
    enhanced = contrast_stretch(smoothed)
    edges = sobel_edges(enhanced)

    threshold = threshold_override if threshold_override is not None else iterative_threshold(enhanced)
    binary = threshold_binary(enhanced, threshold, invert=True)
    binary = majority_filter(binary, radius=1, on_threshold=4)
    binary = remove_small_components(binary, min_size=20)

    mask = foreground_mask(enhanced, min(245, threshold + 25))
    masked_binary = []
    for y, row in enumerate(binary):
        masked_row = []
        for x, value in enumerate(row):
            masked_row.append(1 if value and mask[y][x] else 0)
        masked_binary.append(masked_row)

    skeleton = zhang_suen_thinning(masked_binary)
    endings, bifurcations = detect_feature_points(skeleton, mask, edges)
    final_overlay = overlay_points(enhanced, endings, bifurcations)

    return PipelineResult(
        original_gray=gray,
        smoothed=smoothed,
        enhanced=enhanced,
        edges=edges,
        binary=binary_to_gray(masked_binary),
        skeleton=binary_to_gray(skeleton),
        final_overlay=final_overlay,
        threshold=threshold,
        endings_count=len(endings),
        bifurcations_count=len(bifurcations),
    )

