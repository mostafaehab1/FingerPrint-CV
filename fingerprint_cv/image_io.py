"""Basic BMP and PPM/PGM image utilities implemented from scratch."""

from __future__ import annotations

import struct
from pathlib import Path


def clamp(value: int, low: int = 0, high: int = 255) -> int:
    if value < low:
        return low
    if value > high:
        return high
    return value


def load_bmp(path: str | Path) -> list[list[tuple[int, int, int]]]:
    """Load an uncompressed 24-bit BMP into a 2D RGB list."""
    file_path = Path(path)
    with file_path.open("rb") as handle:
        data = handle.read()

    if data[0:2] != b"BM":
        raise ValueError("Only BMP files are supported.")

    pixel_offset = struct.unpack("<I", data[10:14])[0]
    dib_header_size = struct.unpack("<I", data[14:18])[0]
    if dib_header_size < 40:
        raise ValueError("Unsupported BMP header.")

    width = struct.unpack("<i", data[18:22])[0]
    height = struct.unpack("<i", data[22:26])[0]
    bits_per_pixel = struct.unpack("<H", data[28:30])[0]
    compression = struct.unpack("<I", data[30:34])[0]

    if bits_per_pixel != 24:
        raise ValueError("Only uncompressed 24-bit BMP files are supported.")
    if compression != 0:
        raise ValueError("Compressed BMP files are not supported.")

    top_down = height < 0
    width = abs(width)
    height = abs(height)
    row_stride = ((width * 3 + 3) // 4) * 4

    pixels: list[list[tuple[int, int, int]]] = []
    for row_index in range(height):
        source_row = row_index if top_down else height - 1 - row_index
        row_start = pixel_offset + source_row * row_stride
        row: list[tuple[int, int, int]] = []
        for column in range(width):
            base = row_start + column * 3
            blue = data[base]
            green = data[base + 1]
            red = data[base + 2]
            row.append((red, green, blue))
        pixels.append(row)
    return pixels


def rgb_to_grayscale(image: list[list[tuple[int, int, int]]]) -> list[list[int]]:
    grayscale: list[list[int]] = []
    for row in image:
        gray_row: list[int] = []
        for red, green, blue in row:
            # Integer approximation of 0.299R + 0.587G + 0.114B.
            gray = (299 * red + 587 * green + 114 * blue) // 1000
            gray_row.append(gray)
        grayscale.append(gray_row)
    return grayscale


def save_pgm(path: str | Path, image: list[list[int]]) -> None:
    file_path = Path(path)
    height = len(image)
    width = len(image[0]) if height else 0
    with file_path.open("wb") as handle:
        header = f"P5\n{width} {height}\n255\n".encode("ascii")
        handle.write(header)
        for row in image:
            handle.write(bytes(clamp(value) for value in row))


def save_ppm(path: str | Path, image: list[list[tuple[int, int, int]]]) -> None:
    file_path = Path(path)
    height = len(image)
    width = len(image[0]) if height else 0
    with file_path.open("wb") as handle:
        header = f"P6\n{width} {height}\n255\n".encode("ascii")
        handle.write(header)
        for row in image:
            packed = bytearray()
            for red, green, blue in row:
                packed.extend((clamp(red), clamp(green), clamp(blue)))
            handle.write(packed)


def save_bmp(path: str | Path, image: list[list[tuple[int, int, int]]]) -> None:
    """Save an RGB image as an uncompressed 24-bit BMP."""
    file_path = Path(path)
    height = len(image)
    width = len(image[0]) if height else 0
    row_stride = ((width * 3 + 3) // 4) * 4
    pixel_array_size = row_stride * height
    file_size = 54 + pixel_array_size

    header = bytearray()
    header.extend(b"BM")
    header.extend(struct.pack("<I", file_size))
    header.extend(struct.pack("<HH", 0, 0))
    header.extend(struct.pack("<I", 54))
    header.extend(struct.pack("<I", 40))
    header.extend(struct.pack("<i", width))
    header.extend(struct.pack("<i", height))
    header.extend(struct.pack("<H", 1))
    header.extend(struct.pack("<H", 24))
    header.extend(struct.pack("<I", 0))
    header.extend(struct.pack("<I", pixel_array_size))
    header.extend(struct.pack("<i", 2835))
    header.extend(struct.pack("<i", 2835))
    header.extend(struct.pack("<I", 0))
    header.extend(struct.pack("<I", 0))

    with file_path.open("wb") as handle:
        handle.write(header)
        for row in reversed(image):
            packed = bytearray()
            for red, green, blue in row:
                packed.extend((clamp(blue), clamp(green), clamp(red)))
            while len(packed) < row_stride:
                packed.append(0)
            handle.write(packed)
