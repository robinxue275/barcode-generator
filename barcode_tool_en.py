# -*- coding: utf-8 -*-
"""
Barcode Generator (11 symbologies) - English UI
- GUI: enter content -> select type -> preview -> save as PNG
- CLI: barcode_tool_en.py --cli <type-key> <content> <output.png>
Depends on: python-barcode, qrcode, Pillow
"""
import os
import sys
import tempfile

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from barcode import get_barcode_class
from barcode.writer import ImageWriter
import qrcode
from PIL import Image, ImageTk

APP_TITLE = "Barcode Generator (11 Symbologies)"

# (key, display name, input requirements, sample)
TYPES = [
    ("code128", "Code 128 - General / Logistics",
     "Letters, digits and symbols; the most common barcode for logistics and internal use", "ABC-123456"),
    ("code39",  "Code 39 - Industrial / Asset Tags",
     "Uppercase A-Z, digits 0-9, and - . $ / + % space", "ABC-123"),
    ("ean13",   "EAN-13 - Retail Products",
     "12 digits; the check digit is calculated automatically", "590123412345"),
    ("ean8",    "EAN-8 - Small Products",
     "7 digits; the check digit is added automatically", "9638507"),
    ("upca",    "UPC-A - North American Products",
     "11 to 12 digits", "36000291453"),
    ("itf",     "ITF-14 - Cartons / Shipping",
     "13 digits (commonly used for SSCC / carton codes)", "1234567890123"),
    ("gs1_128", "GS1-128 - Logistics Units",
     "Application identifier format, e.g. (01)01234567890128", "(01)01234567890128"),
    ("codabar", "Codabar - Libraries / Medical",
     "Digits and - $ : . / + ; leading/trailing A-D are optional (added automatically)", "123456"),
    ("isbn13",  "ISBN - Books",
     "13 digits starting with 978/979; the check digit is added automatically", "978316148410"),
    ("pzn",     "PZN - Pharmaceutical Code",
     "6 digits (German Pharma Central Number, PZN-7)", "123456"),
    ("qr",      "QR Code - Mobile Scanning",
     "Any text, including non-ASCII characters and URLs; highest data capacity", "https://example.com Hello"),
]

BARCODE_LIB_NAME = {
    "code128": "code128", "code39": "code39", "ean13": "ean13", "ean8": "ean8",
    "upca": "upca", "itf": "itf", "gs1_128": "gs1_128", "codabar": "codabar",
    "isbn13": "isbn13", "pzn": "pzn",
}

WRITER_OPTIONS = {
    "module_width": 0.6,
    "module_height": 18.0,
    "font_size": 11,
    "text_distance": 6.0,
    "quiet_zone": 4.0,
}


def _resolve_font():
    """Font for the human-readable text under linear barcodes.

    In a one-file PyInstaller build, python-barcode's bundled DejaVuSansMono.ttf
    may be missing, so fall back to a Windows system font to always render text.
    """
    import barcode as _bc
    candidates = [
        os.path.join(os.path.dirname(_bc.__file__), "fonts", "DejaVuSansMono.ttf"),
    ]
    sysfonts = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    candidates += [
        os.path.join(sysfonts, "consola.ttf"),
        os.path.join(sysfonts, "arial.ttf"),
        os.path.join(sysfonts, "msyh.ttc"),
        os.path.join(sysfonts, "simsun.ttc"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


_FONT_PATH = _resolve_font()


def _make_writer():
    writer = ImageWriter()
    if _FONT_PATH:
        writer.font_path = _FONT_PATH
    return writer


def make_image(key, content):
    """Generate a barcode image (RGB PIL.Image) for the given type/content."""
    content = str(content).strip()
    if not content:
        raise ValueError("Please enter content.")

    if key == "qr":
        qr = qrcode.QRCode(
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10, border=4,
        )
        qr.add_data(content)
        qr.make(fit=True)
        tmp = os.path.join(tempfile.gettempdir(), "barcode_tool_en_qr_tmp.png")
        qr.make_image(fill_color="black", back_color="white").save(tmp)
    else:
        if key == "codabar":
            c = content.upper()
            if c[0] not in "ABCD" or c[-1] not in "ABCD":
                c = "A" + c + "A"
            content = c
        cls = get_barcode_class(BARCODE_LIB_NAME[key])
        code = cls(content, writer=_make_writer())
        tmp = os.path.join(tempfile.gettempdir(), "barcode_tool_en_bc_tmp")
        tmp = code.save(tmp, options=WRITER_OPTIONS)  # returns the full .png path

    img = Image.open(tmp).convert("RGB")
    try:
        os.remove(tmp)
    except OSError:
        pass
    return img


class App:
    PREVIEW_W, PREVIEW_H = 620, 280

    def __init__(self, root):
        self.root = root
        root.title(APP_TITLE)
        root.minsize(740, 500)
        try:
            root.tk.call("tk", "scaling", 1.25)
        except tk.TclError:
            pass
        self.font = ("Segoe UI", 10)
        self.font_bold = ("Segoe UI", 10, "bold")

        self._build_ui()
        self._current = None  # current PIL.Image

    # ---------- UI ----------
    def _build_ui(self):
        pad = {"padx": 10, "pady": 4}

        top = ttk.Frame(self.root)
        top.pack(fill="x", **pad)

        ttk.Label(top, text="Content:", font=self.font).grid(row=0, column=0, sticky="w")
        self.var_content = tk.StringVar(value="ABC-123456")
        entry = ttk.Entry(top, textvariable=self.var_content, font=("Segoe UI", 12), width=52)
        entry.grid(row=0, column=1, columnspan=2, sticky="we", padx=(2, 0), pady=2)
        entry.bind("<Return>", lambda e: self.on_generate())

        ttk.Label(top, text="Type:", font=self.font).grid(row=1, column=0, sticky="w")
        self.var_type = tk.StringVar(value=TYPES[0][1])
        combo = ttk.Combobox(top, textvariable=self.var_type, state="readonly",
                             values=[t[1] for t in TYPES], width=38, font=self.font)
        combo.grid(row=1, column=1, sticky="w", padx=(2, 0))
        combo.bind("<<ComboboxSelected>>", self.on_type_change)

        btn = ttk.Button(top, text="Generate Preview", command=self.on_generate)
        btn.grid(row=1, column=2, sticky="e", padx=(6, 0))

        self.var_hint = tk.StringVar(value=TYPES[0][2])
        ttk.Label(top, textvariable=self.var_hint, font=("Segoe UI", 9),
                  foreground="#666666").grid(row=2, column=1, columnspan=2, sticky="w", padx=(2, 0))

        top.columnconfigure(1, weight=1)

        frame = ttk.LabelFrame(self.root, text=" Preview ", padding=6)
        frame.pack(fill="both", expand=True, **pad)
        self.preview = ttk.Label(frame, anchor="center")
        self.preview.pack(fill="both", expand=True)

        bottom = ttk.Frame(self.root)
        bottom.pack(fill="x", **pad)
        ttk.Button(bottom, text="Save PNG...", command=self.on_save).pack(side="right")
        ttk.Button(bottom, text="Use Sample", command=self.on_sample).pack(side="right", padx=6)
        self.var_status = tk.StringVar(value="Enter content, then click \"Generate Preview\".")
        ttk.Label(self.root, textvariable=self.var_status, font=("Segoe UI", 9),
                  foreground="#333333").pack(fill="x", padx=10, pady=(0, 8))

    # ---------- Logic ----------
    def _selected_type(self):
        for t in TYPES:
            if t[1] == self.var_type.get():
                return t
        return TYPES[0]

    def on_type_change(self, _event=None):
        t = self._selected_type()
        self.var_hint.set(t[2])

    def on_sample(self):
        self.var_content.set(self._selected_type()[3])

    def on_generate(self):
        t = self._selected_type()
        try:
            img = make_image(t[0], self.var_content.get())
        except Exception as exc:  # invalid input for the selected symbology
            messagebox.showerror(
                "Generation Failed",
                f"{exc}\n\n"
                f"Selected type: {t[1]}\n"
                f"Input requirements: {t[2]}\n\n"
                f"Click \"Use Sample\" to fill in valid content for this type.")
            self.var_status.set("Generation failed. Please check the input requirements.")
            return

        self._current = img
        self._show_preview(img)
        self.var_status.set(
            f"Generated {t[1]}  |  Image size: {img.width}x{img.height} px  |  Click \"Save PNG...\" to export")

    def _show_preview(self, img):
        ratio = min(self.PREVIEW_W / img.width, self.PREVIEW_H / img.height, 1.0)
        size = (max(1, int(img.width * ratio)), max(1, int(img.height * ratio)))
        thumb = img.resize(size, Image.LANCZOS)
        self._photo = ImageTk.PhotoImage(thumb)
        self.preview.configure(image=self._photo)

    def on_save(self):
        if self._current is None:
            messagebox.showinfo("Info", "Please click \"Generate Preview\" first.")
            return
        t = self._selected_type()
        content = self.var_content.get().strip()[:24].replace("/", "_").replace("\\", "_") or "barcode"
        initial = f"{content}_{t[0]}.png"
        path = filedialog.asksaveasfilename(
            title="Save Barcode Image",
            defaultextension=".png",
            initialfile=initial,
            filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")])
        if not path:
            return
        try:
            self._current.save(path, "PNG")
        except Exception as exc:
            messagebox.showerror("Save Failed", str(exc))
            return
        self.var_status.set(f"Saved: {path}")


def main_gui():
    root = tk.Tk()
    App(root)
    root.mainloop()


def main_cli():
    """Usage: --cli <type-key> <content> <output.png>"""
    if len(sys.argv) < 5:
        print("Usage: --cli <type-key> <content> <output.png>")
        print("Available type keys:", ", ".join(t[0] for t in TYPES))
        sys.exit(2)
    key, content, out = sys.argv[2], sys.argv[3], sys.argv[4]
    if key not in dict((t[0], None) for t in TYPES):
        print(f"Unknown type: {key}")
        sys.exit(2)
    try:
        make_image(key, content).save(out, "PNG")
    except Exception as exc:
        print(f"Failed: {exc}")
        sys.exit(1)
    print(f"Saved: {out}")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--cli":
        main_cli()
    else:
        main_gui()
