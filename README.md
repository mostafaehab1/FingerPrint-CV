# Fingerprint Ridge Enhancement and Feature Highlighter

A complete Computer Vision mini-project built under strict academic constraints:

- no OpenCV
- no NumPy
- no PIL
- only Python standard library
- all image processing implemented from scratch with loops, arrays, and math

The project takes a fingerprint image, applies multiple image-processing stages, and shows a final output with candidate ridge endings and bifurcation-like points highlighted in a GUI.

## Project Pipeline

1. **Input image**
   - The program reads a `24-bit BMP` fingerprint image from scratch.
2. **Grayscale conversion**
   - Converts RGB to intensity values.
3. **Mean filtering**
   - Reduces noise and smooths broken ridge regions.
4. **Contrast stretching**
   - Improves ridge/background separation.
5. **Sobel edge detection**
   - Highlights ridge boundaries for visualization and point filtering.
6. **Thresholding**
   - Converts the enhanced image into a binary ridge map.
7. **Binary cleanup**
   - Applies neighborhood cleanup and removes tiny noisy components.
8. **Thinning**
   - Uses Zhang-Suen thinning to reduce ridges to a 1-pixel skeleton.
9. **Feature highlighting**
   - Uses crossing-number logic to mark candidate ridge endings and candidate bifurcations.

## GUI Features

- Open any supported BMP fingerprint image
- Load 3 bundled sample images
- Auto threshold mode
- Manual threshold adjustment
- View all main stages of the pipeline
- Export current stage outputs for the report/demo

## File Structure

- [main.py](D:/cursor%20-%20cv/main.py)
- [fingerprint_cv/image_io.py](D:/cursor%20-%20cv/fingerprint_cv/image_io.py)
- [fingerprint_cv/processing.py](D:/cursor%20-%20cv/fingerprint_cv/processing.py)
- [fingerprint_cv/pipeline.py](D:/cursor%20-%20cv/fingerprint_cv/pipeline.py)
- [fingerprint_cv/gui.py](D:/cursor%20-%20cv/fingerprint_cv/gui.py)
- [assets/samples](D:/cursor%20-%20cv/assets/samples)
- [docs/INTERNET_SOURCES.md](D:/cursor%20-%20cv/docs/INTERNET_SOURCES.md)

## How To Run

Use Python 3 with Tkinter available:

```bash
python main.py
```

## Supported Input Format

To keep the implementation simple and fully explainable, the project currently supports:

- uncompressed `24-bit BMP`

This is intentional. Reading JPEG/PNG/TIFF from scratch would add a lot of complexity that is not necessary for the course goals.

## Suggested Team Split

### Student 1
- BMP reader/writer
- grayscale conversion
- filtering
- thresholding
- edge detection

### Student 2
- thinning
- feature point detection
- GUI
- export/report preparation

## Notes For Presentation

- Present this as an **image enhancement and feature-highlighting** system.
- Do **not** claim full biometric recognition or identity matching.
- Use the phrase **candidate feature points** because the result depends on thresholding and image quality.

## Quick Verification

The bundled samples were tested successfully with the current pipeline:

- `1_1.bmp`
- `8_4.bmp`
- `14_6.bmp`

Each runs end-to-end and produces:

- enhanced fingerprint image
- edge image
- binary ridge image
- final overlay with highlighted candidate points

