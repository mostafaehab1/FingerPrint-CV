"""Image processing functions implemented with loops and basic math only."""

from __future__ import annotations

import math
from collections import deque


def copy_gray(image: list[list[int]]) -> list[list[int]]:
    return [row[:] for row in image]


def width_of(image: list[list[int]]) -> int:
    return len(image[0]) if image else 0


def height_of(image: list[list[int]]) -> int:
    return len(image)


def get_pixel(image: list[list[int]], y: int, x: int) -> int:
    height = height_of(image)
    width = width_of(image)
    if y < 0:
        y = 0
    elif y >= height:
        y = height - 1
    if x < 0:
        x = 0
    elif x >= width:
        x = width - 1
    return image[y][x]


def mean_filter(image: list[list[int]], kernel_size: int = 3) -> list[list[int]]:
    radius = kernel_size // 2
    height = height_of(image)
    width = width_of(image)
    output = [[0 for _ in range(width)] for _ in range(height)]
    area = kernel_size * kernel_size
    for y in range(height):
        for x in range(width):
            total = 0
            for ky in range(-radius, radius + 1):
                for kx in range(-radius, radius + 1):
                    total += get_pixel(image, y + ky, x + kx)
            output[y][x] = total // area
    return output


def contrast_stretch(image: list[list[int]]) -> list[list[int]]:
    minimum = 255
    maximum = 0
    for row in image:
        for value in row:
            if value < minimum:
                minimum = value
            if value > maximum:
                maximum = value
    if maximum == minimum:
        return copy_gray(image)

    scale = 255.0 / (maximum - minimum)
    output = []
    for row in image:
        new_row = []
        for value in row:
            stretched = int((value - minimum) * scale)
            if stretched < 0:
                stretched = 0
            elif stretched > 255:
                stretched = 255
            new_row.append(stretched)
        output.append(new_row)
    return output


def sobel_edges(image: list[list[int]]) -> list[list[int]]:
    gx_kernel = [
        [-1, 0, 1],
        [-2, 0, 2],
        [-1, 0, 1],
    ]
    gy_kernel = [
        [-1, -2, -1],
        [0, 0, 0],
        [1, 2, 1],
    ]
    height = height_of(image)
    width = width_of(image)
    output = [[0 for _ in range(width)] for _ in range(height)]
    max_magnitude = 1

    magnitudes = [[0.0 for _ in range(width)] for _ in range(height)]
    for y in range(height):
        for x in range(width):
            gx = 0
            gy = 0
            for ky in range(3):
                for kx in range(3):
                    pixel = get_pixel(image, y + ky - 1, x + kx - 1)
                    gx += pixel * gx_kernel[ky][kx]
                    gy += pixel * gy_kernel[ky][kx]
            magnitude = math.sqrt(gx * gx + gy * gy)
            magnitudes[y][x] = magnitude
            if magnitude > max_magnitude:
                max_magnitude = magnitude

    scale = 255.0 / max_magnitude
    for y in range(height):
        for x in range(width):
            output[y][x] = int(magnitudes[y][x] * scale)
    return output


def iterative_threshold(image: list[list[int]]) -> int:
    total = 0
    count = 0
    for row in image:
        for value in row:
            total += value
            count += 1
    threshold = total // max(count, 1)

    for _ in range(20):
        lower_sum = 0
        lower_count = 0
        upper_sum = 0
        upper_count = 0
        for row in image:
            for value in row:
                if value <= threshold:
                    lower_sum += value
                    lower_count += 1
                else:
                    upper_sum += value
                    upper_count += 1
        if lower_count == 0 or upper_count == 0:
            break
        lower_mean = lower_sum // lower_count
        upper_mean = upper_sum // upper_count
        new_threshold = (lower_mean + upper_mean) // 2
        if abs(new_threshold - threshold) <= 1:
            threshold = new_threshold
            break
        threshold = new_threshold
    return threshold


def threshold_binary(image: list[list[int]], threshold: int, invert: bool = False) -> list[list[int]]:
    output = []
    for row in image:
        new_row = []
        for value in row:
            state = 1 if value >= threshold else 0
            if invert:
                state = 1 - state
            new_row.append(state)
        output.append(new_row)
    return output


def binary_to_gray(image: list[list[int]]) -> list[list[int]]:
    return [[255 if value else 0 for value in row] for row in image]


def majority_filter(binary: list[list[int]], radius: int = 1, on_threshold: int = 5) -> list[list[int]]:
    height = height_of(binary)
    width = width_of(binary)
    output = [[0 for _ in range(width)] for _ in range(height)]
    for y in range(height):
        for x in range(width):
            total = 0
            for ky in range(-radius, radius + 1):
                for kx in range(-radius, radius + 1):
                    yy = y + ky
                    xx = x + kx
                    if 0 <= yy < height and 0 <= xx < width:
                        total += binary[yy][xx]
            output[y][x] = 1 if total >= on_threshold else 0
    return output


def remove_small_components(binary: list[list[int]], min_size: int = 20) -> list[list[int]]:
    height = height_of(binary)
    width = width_of(binary)
    visited = [[False for _ in range(width)] for _ in range(height)]
    output = [[0 for _ in range(width)] for _ in range(height)]
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    for y in range(height):
        for x in range(width):
            if binary[y][x] == 0 or visited[y][x]:
                continue
            queue = deque([(y, x)])
            visited[y][x] = True
            component: list[tuple[int, int]] = []
            while queue:
                current_y, current_x = queue.popleft()
                component.append((current_y, current_x))
                for dy, dx in directions:
                    ny = current_y + dy
                    nx = current_x + dx
                    if 0 <= ny < height and 0 <= nx < width:
                        if binary[ny][nx] == 1 and not visited[ny][nx]:
                            visited[ny][nx] = True
                            queue.append((ny, nx))
            if len(component) >= min_size:
                for py, px in component:
                    output[py][px] = 1
    return output


def count_neighbors(binary: list[list[int]], y: int, x: int) -> int:
    total = 0
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy == 0 and dx == 0:
                continue
            if binary[y + dy][x + dx]:
                total += 1
    return total


def count_transitions(binary: list[list[int]], y: int, x: int) -> int:
    p2 = binary[y - 1][x]
    p3 = binary[y - 1][x + 1]
    p4 = binary[y][x + 1]
    p5 = binary[y + 1][x + 1]
    p6 = binary[y + 1][x]
    p7 = binary[y + 1][x - 1]
    p8 = binary[y][x - 1]
    p9 = binary[y - 1][x - 1]
    neighbors = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
    transitions = 0
    for index in range(8):
        if neighbors[index] == 0 and neighbors[index + 1] == 1:
            transitions += 1
    return transitions


def zhang_suen_thinning(binary: list[list[int]], iterations: int = 25) -> list[list[int]]:
    image = [row[:] for row in binary]
    height = height_of(image)
    width = width_of(image)

    for _ in range(iterations):
        changed = False
        to_remove: list[tuple[int, int]] = []
        for y in range(1, height - 1):
            for x in range(1, width - 1):
                if image[y][x] == 0:
                    continue
                neighbors = count_neighbors(image, y, x)
                transitions = count_transitions(image, y, x)
                p2 = image[y - 1][x]
                p4 = image[y][x + 1]
                p6 = image[y + 1][x]
                p8 = image[y][x - 1]
                if (
                    2 <= neighbors <= 6
                    and transitions == 1
                    and p2 * p4 * p6 == 0
                    and p4 * p6 * p8 == 0
                ):
                    to_remove.append((y, x))
        if to_remove:
            changed = True
            for y, x in to_remove:
                image[y][x] = 0

        to_remove = []
        for y in range(1, height - 1):
            for x in range(1, width - 1):
                if image[y][x] == 0:
                    continue
                neighbors = count_neighbors(image, y, x)
                transitions = count_transitions(image, y, x)
                p2 = image[y - 1][x]
                p4 = image[y][x + 1]
                p6 = image[y + 1][x]
                p8 = image[y][x - 1]
                if (
                    2 <= neighbors <= 6
                    and transitions == 1
                    and p2 * p4 * p8 == 0
                    and p2 * p6 * p8 == 0
                ):
                    to_remove.append((y, x))
        if to_remove:
            changed = True
            for y, x in to_remove:
                image[y][x] = 0

        if not changed:
            break
    return image


def foreground_mask(image: list[list[int]], threshold: int) -> list[list[int]]:
    mask = threshold_binary(image, threshold, invert=True)
    mask = majority_filter(mask, radius=1, on_threshold=4)
    mask = remove_small_components(mask, min_size=80)
    return mask


def detect_feature_points(
    skeleton: list[list[int]],
    mask: list[list[int]],
    edge_image: list[list[int]],
    border_margin: int = 12,
) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    height = height_of(skeleton)
    width = width_of(skeleton)
    endings: list[tuple[int, int]] = []
    bifurcations: list[tuple[int, int]] = []

    for y in range(border_margin, height - border_margin):
        for x in range(border_margin, width - border_margin):
            if skeleton[y][x] == 0:
                continue
            if mask[y][x] == 0:
                continue
            if edge_image[y][x] < 20:
                continue
            neighbors = count_neighbors(skeleton, y, x)
            transitions = count_transitions(skeleton, y, x)
            if neighbors >= 1 and transitions == 1:
                endings.append((x, y))
            elif neighbors >= 3 and transitions == 3:
                bifurcations.append((x, y))

    return suppress_close_points(endings, minimum_distance=10), suppress_close_points(
        bifurcations, minimum_distance=12
    )


def suppress_close_points(points: list[tuple[int, int]], minimum_distance: int) -> list[tuple[int, int]]:
    accepted: list[tuple[int, int]] = []
    distance_squared = minimum_distance * minimum_distance
    for point in points:
        keep = True
        px, py = point
        for ax, ay in accepted:
            dx = px - ax
            dy = py - ay
            if dx * dx + dy * dy < distance_squared:
                keep = False
                break
        if keep:
            accepted.append(point)
    return accepted


def overlay_points(
    base_gray: list[list[int]],
    endings: list[tuple[int, int]],
    bifurcations: list[tuple[int, int]],
) -> list[list[tuple[int, int, int]]]:
    rgb_image: list[list[tuple[int, int, int]]] = []
    for row in base_gray:
        rgb_row = []
        for value in row:
            rgb_row.append((value, value, value))
        rgb_image.append(rgb_row)

    for x, y in endings:
        draw_cross(rgb_image, x, y, color=(255, 40, 40), radius=3)
    for x, y in bifurcations:
        draw_cross(rgb_image, x, y, color=(40, 80, 255), radius=3)
    return rgb_image


def draw_cross(
    image: list[list[tuple[int, int, int]]],
    x: int,
    y: int,
    color: tuple[int, int, int],
    radius: int = 3,
) -> None:
    height = len(image)
    width = len(image[0]) if height else 0
    for offset in range(-radius, radius + 1):
        xx = x + offset
        yy = y + offset
        if 0 <= xx < width and 0 <= y < height:
            image[y][xx] = color
        if 0 <= yy < height and 0 <= x < width:
            image[yy][x] = color
