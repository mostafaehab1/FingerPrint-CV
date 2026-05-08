"""Tkinter GUI for the fingerprint enhancement project."""

from __future__ import annotations

import tempfile
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .image_io import save_bmp, save_pgm, save_ppm
from .pipeline import PipelineResult, run_pipeline


class FingerprintApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Fingerprint Ridge Enhancement and Feature Highlighter")
        self.root.geometry("1200x820")
        self.root.minsize(980, 720)

        self.temp_dir = Path(tempfile.mkdtemp(prefix="fingerprint_cv_"))
        self.current_path: str | None = None
        self.current_result: PipelineResult | None = None
        self.stage_images: list[tk.PhotoImage] = []

        self.threshold_var = tk.IntVar(value=0)
        self.auto_threshold_var = tk.BooleanVar(value=True)
        self.status_var = tk.StringVar(value="Load a BMP fingerprint image to start.")
        self.stats_var = tk.StringVar(value="No image loaded.")

        self._build_layout()

    def _build_layout(self) -> None:
        container = ttk.Frame(self.root, padding=12)
        container.pack(fill="both", expand=True)

        controls = ttk.Frame(container)
        controls.pack(fill="x")

        ttk.Button(controls, text="Open BMP Image", command=self.open_image).pack(side="left", padx=(0, 8))
        ttk.Button(controls, text="Load Sample 1", command=lambda: self.load_sample("1_1.bmp")).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(controls, text="Load Sample 2", command=lambda: self.load_sample("8_4.bmp")).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(controls, text="Load Sample 3", command=lambda: self.load_sample("14_6.bmp")).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(controls, text="Export Current Stages", command=self.export_current_stages).pack(
            side="left", padx=(8, 8)
        )
        ttk.Checkbutton(
            controls,
            text="Auto Threshold",
            variable=self.auto_threshold_var,
            command=self.on_threshold_mode_changed,
        ).pack(side="left", padx=(12, 4))

        self.threshold_scale = ttk.Scale(
            controls,
            from_=40,
            to=220,
            orient="horizontal",
            command=self.on_scale_changed,
        )
        self.threshold_scale.pack(side="left", fill="x", expand=True, padx=(8, 8))
        self.threshold_label = ttk.Label(controls, text="Threshold: auto")
        self.threshold_label.pack(side="left")

        info_frame = ttk.Frame(container, padding=(0, 10, 0, 10))
        info_frame.pack(fill="x")
        ttk.Label(info_frame, textvariable=self.status_var).pack(anchor="w")
        ttk.Label(info_frame, textvariable=self.stats_var).pack(anchor="w", pady=(4, 0))

        notes = (
            "Pipeline: Grayscale -> Mean Filter -> Contrast Stretch -> Sobel Edges -> "
            "Threshold -> Cleanup -> Thinning -> Feature Highlighting"
        )
        ttk.Label(info_frame, text=notes, foreground="#444444").pack(anchor="w", pady=(4, 0))

        self.grid_frame = ttk.Frame(container)
        self.grid_frame.pack(fill="both", expand=True)

        self.stage_labels: list[ttk.Label] = []
        self.image_labels: list[ttk.Label] = []
        captions = [
            "Original Grayscale",
            "Smoothed",
            "Enhanced",
            "Sobel Edges",
            "Binary Ridges",
            "Final Feature Overlay",
        ]
        for index, caption in enumerate(captions):
            row = index // 3
            column = index % 3
            cell = ttk.Frame(self.grid_frame, padding=6)
            cell.grid(row=row, column=column, sticky="nsew")
            self.grid_frame.columnconfigure(column, weight=1)
            self.grid_frame.rowconfigure(row, weight=1)

            ttk.Label(cell, text=caption).pack(anchor="center", pady=(0, 6))
            image_label = ttk.Label(cell, text="No image", anchor="center")
            image_label.pack(fill="both", expand=True)
            self.image_labels.append(image_label)
            self.stage_labels.append(image_label)

        self.on_threshold_mode_changed()

    def sample_dir(self) -> Path:
        return Path(__file__).resolve().parent.parent / "assets" / "samples"

    def load_sample(self, filename: str) -> None:
        path = self.sample_dir() / filename
        self.current_path = str(path)
        self.process_current_image()

    def open_image(self) -> None:
        selected = filedialog.askopenfilename(
            title="Open 24-bit BMP fingerprint image",
            filetypes=[("BMP files", "*.bmp"), ("All files", "*.*")],
        )
        if selected:
            self.current_path = selected
            self.process_current_image()

    def on_threshold_mode_changed(self) -> None:
        if self.auto_threshold_var.get():
            self.threshold_scale.state(["disabled"])
            self.threshold_label.config(text="Threshold: auto")
        else:
            self.threshold_scale.state(["!disabled"])
            manual_value = int(float(self.threshold_scale.get()))
            self.threshold_var.set(manual_value)
            self.threshold_label.config(text=f"Threshold: {manual_value}")
        if self.current_path:
            self.process_current_image()

    def on_scale_changed(self, value: str) -> None:
        manual_value = int(float(value))
        self.threshold_var.set(manual_value)
        if not self.auto_threshold_var.get():
            self.threshold_label.config(text=f"Threshold: {manual_value}")
            if self.current_path:
                self.process_current_image()

    def process_current_image(self) -> None:
        if not self.current_path:
            return
        try:
            threshold_override = None if self.auto_threshold_var.get() else self.threshold_var.get()
            result = run_pipeline(self.current_path, threshold_override=threshold_override)
            self.current_result = result
            if self.auto_threshold_var.get():
                self.threshold_scale.set(result.threshold)
                self.threshold_label.config(text=f"Threshold: auto ({result.threshold})")
            self.status_var.set(f"Loaded: {self.current_path}")
            self.stats_var.set(
                f"Detected candidate ridge endings: {result.endings_count} | "
                f"candidate bifurcations: {result.bifurcations_count}"
            )
            self.render_result(result)
        except Exception as error:  # pragma: no cover - GUI error path
            messagebox.showerror("Processing Error", str(error))

    def render_result(self, result: PipelineResult) -> None:
        self.stage_images = []
        images_to_show = [
            self._create_photo_from_gray("original.pgm", result.original_gray),
            self._create_photo_from_gray("smoothed.pgm", result.smoothed),
            self._create_photo_from_gray("enhanced.pgm", result.enhanced),
            self._create_photo_from_gray("edges.pgm", result.edges),
            self._create_photo_from_gray("binary.pgm", result.binary),
            self._create_photo_from_rgb("final.ppm", result.final_overlay),
        ]
        self.stage_images.extend(images_to_show)
        for label, photo in zip(self.image_labels, images_to_show):
            label.configure(image=photo, text="")
            label.image = photo

    def export_current_stages(self) -> None:
        if not self.current_result or not self.current_path:
            messagebox.showinfo("Export", "Load an image first.")
            return
        export_dir = Path(__file__).resolve().parent.parent / "exports"
        export_dir.mkdir(exist_ok=True)
        stem = Path(self.current_path).stem
        save_pgm(export_dir / f"{stem}_original.pgm", self.current_result.original_gray)
        save_pgm(export_dir / f"{stem}_smoothed.pgm", self.current_result.smoothed)
        save_pgm(export_dir / f"{stem}_enhanced.pgm", self.current_result.enhanced)
        save_pgm(export_dir / f"{stem}_edges.pgm", self.current_result.edges)
        save_pgm(export_dir / f"{stem}_binary.pgm", self.current_result.binary)
        save_pgm(export_dir / f"{stem}_skeleton.pgm", self.current_result.skeleton)
        save_bmp(export_dir / f"{stem}_final.bmp", self.current_result.final_overlay)
        messagebox.showinfo("Export", f"Stage images saved to:\n{export_dir}")

    def _create_photo_from_gray(self, filename: str, image: list[list[int]]) -> tk.PhotoImage:
        path = self.temp_dir / filename
        save_pgm(path, image)
        return tk.PhotoImage(file=str(path))

    def _create_photo_from_rgb(
        self, filename: str, image: list[list[tuple[int, int, int]]]
    ) -> tk.PhotoImage:
        path = self.temp_dir / filename
        save_ppm(path, image)
        return tk.PhotoImage(file=str(path))


def run_app() -> None:
    root = tk.Tk()
    style = ttk.Style()
    if "vista" in style.theme_names():
        style.theme_use("vista")
    app = FingerprintApp(root)
    root.mainloop()
