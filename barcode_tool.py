# -*- coding: utf-8 -*-
"""
条码生成器（11 种码制）
- 图形界面：输入内容 -> 选择类型 -> 预览 -> 保存 PNG
- 命令行：barcode_tool.py --cli <类型key> <内容> <输出.png>
依赖：python-barcode、qrcode、Pillow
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

APP_TITLE = "条码生成器（11 种码制）"

# (key, 显示名, 输入要求说明, 默认示例)
TYPES = [
    ("code128", "Code 128 · 通用物流", "支持字母 / 数字 / 符号，物流与内部管理最常用", "ABC-123456"),
    ("code39",  "Code 39 · 工业/资产", "大写字母 A-Z、数字 0-9 与 - . $ / + % 空格", "ABC-123"),
    ("ean13",   "EAN-13 · 商品零售", "12 位数字，校验位自动计算补齐", "590123412345"),
    ("ean8",    "EAN-8 · 小型商品", "7 位数字，校验位自动补齐", "9638507"),
    ("upca",    "UPC-A · 北美商品", "11~12 位数字", "36000291453"),
    ("itf",     "ITF-14 · 外箱储运", "13 位数字（储运包装代码 SSCC/箱码常用）", "1234567890123"),
    ("gs1_128", "GS1-128 · 物流单元", "应用标识符格式，如 (01)01234567890128", "(01)01234567890128"),
    ("codabar", "Codabar · 图书/医疗", "数字与 - $ : . / + ，首尾 A~D 可省略（自动补）", "123456"),
    ("isbn13",  "ISBN · 图书条码", "978/979 开头的 12 位数字，校验位自动补齐", "978316148410"),
    ("pzn",     "PZN · 药品码", "6 位数字（德国药品中心码 PZN-7）", "123456"),
    ("qr",      "QR 码 · 手机扫码", "任意文本，支持中文、网址，信息量最大", "https://example.com 你好"),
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
    """条码下方文字所用字体。

    打包成单文件 exe 后，python-barcode 自带的 DejaVuSansMono.ttf 可能不在
    解包目录里，因此按顺序回退到系统字体，保证任何环境下都能渲染文字。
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
    """按类型生成条码，返回 PIL.Image（RGB）。失败抛异常。"""
    content = str(content).strip()
    if not content:
        raise ValueError("请输入内容")

    if key == "qr":
        qr = qrcode.QRCode(
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10, border=4,
        )
        qr.add_data(content)
        qr.make(fit=True)
        tmp = os.path.join(tempfile.gettempdir(), "barcode_tool_qr_tmp.png")
        qr.make_image(fill_color="black", back_color="white").save(tmp)
    else:
        if key == "codabar":
            c = content.upper()
            if c[0] not in "ABCD" or c[-1] not in "ABCD":
                c = "A" + c + "A"
            content = c
        cls = get_barcode_class(BARCODE_LIB_NAME[key])
        code = cls(content, writer=_make_writer())
        tmp = os.path.join(tempfile.gettempdir(), "barcode_tool_bc_tmp")
        tmp = code.save(tmp, options=WRITER_OPTIONS)  # 返回带 .png 的完整路径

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
        root.minsize(700, 500)
        try:
            root.tk.call("tk", "scaling", 1.25)
        except tk.TclError:
            pass
        self.font = ("Microsoft YaHei UI", 10)
        self.font_bold = ("Microsoft YaHei UI", 10, "bold")

        self._build_ui()
        self._current = None  # 当前 PIL.Image

    # ---------- 界面 ----------
    def _build_ui(self):
        pad = {"padx": 10, "pady": 4}

        top = ttk.Frame(self.root)
        top.pack(fill="x", **pad)

        ttk.Label(top, text="内容：", font=self.font).grid(row=0, column=0, sticky="w")
        self.var_content = tk.StringVar(value="ABC-123456")
        entry = ttk.Entry(top, textvariable=self.var_content, font=("Microsoft YaHei UI", 12), width=52)
        entry.grid(row=0, column=1, columnspan=2, sticky="we", padx=(2, 0), pady=2)
        entry.bind("<Return>", lambda e: self.on_generate())

        ttk.Label(top, text="类型：", font=self.font).grid(row=1, column=0, sticky="w")
        self.var_type = tk.StringVar(value=TYPES[0][1])
        combo = ttk.Combobox(top, textvariable=self.var_type, state="readonly",
                             values=[t[1] for t in TYPES], width=30, font=self.font)
        combo.grid(row=1, column=1, sticky="w", padx=(2, 0))
        combo.bind("<<ComboboxSelected>>", self.on_type_change)

        btn = ttk.Button(top, text="生成预览", command=self.on_generate)
        btn.grid(row=1, column=2, sticky="e", padx=(6, 0))

        self.var_hint = tk.StringVar(value=TYPES[0][2])
        ttk.Label(top, textvariable=self.var_hint, font=("Microsoft YaHei UI", 9),
                  foreground="#666666").grid(row=2, column=1, columnspan=2, sticky="w", padx=(2, 0))

        top.columnconfigure(1, weight=1)

        # 预览区
        frame = ttk.LabelFrame(self.root, text=" 预览 ", padding=6)
        frame.pack(fill="both", expand=True, **pad)
        self.preview = ttk.Label(frame, anchor="center")
        self.preview.pack(fill="both", expand=True)

        # 底部
        bottom = ttk.Frame(self.root)
        bottom.pack(fill="x", **pad)
        ttk.Button(bottom, text="保存 PNG…", command=self.on_save).pack(side="right")
        ttk.Button(bottom, text="填入示例", command=self.on_sample).pack(side="right", padx=6)
        self.var_status = tk.StringVar(value="请输入内容后点击“生成预览”。")
        ttk.Label(self.root, textvariable=self.var_status, font=("Microsoft YaHei UI", 9),
                  foreground="#333333").pack(fill="x", padx=10, pady=(0, 8))

    # ---------- 逻辑 ----------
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
        except Exception as exc:  # 输入不符合该码制要求时给出友好提示
            messagebox.showerror(
                "生成失败",
                f"{exc}\n\n"
                f"所选类型：{t[1]}\n"
                f"输入要求：{t[2]}\n\n"
                f"可点击“填入示例”查看该类型的合法内容。")
            self.var_status.set("生成失败，请检查内容是否符合该码制的输入要求。")
            return

        self._current = img
        self._show_preview(img)
        self.var_status.set(
            f"已生成 {t[1]}  ·  图片 {img.width}×{img.height} 像素  ·  可点击“保存 PNG…”导出")

    def _show_preview(self, img):
        ratio = min(self.PREVIEW_W / img.width, self.PREVIEW_H / img.height, 1.0)
        size = (max(1, int(img.width * ratio)), max(1, int(img.height * ratio)))
        thumb = img.resize(size, Image.LANCZOS)
        self._photo = ImageTk.PhotoImage(thumb)
        self.preview.configure(image=self._photo)

    def on_save(self):
        if self._current is None:
            messagebox.showinfo("提示", "请先点击“生成预览”。")
            return
        t = self._selected_type()
        content = self.var_content.get().strip()[:24].replace("/", "_").replace("\\", "_") or "barcode"
        initial = f"{content}_{t[0]}.png"
        path = filedialog.asksaveasfilename(
            title="保存条码图片",
            defaultextension=".png",
            initialfile=initial,
            filetypes=[("PNG 图片", "*.png"), ("所有文件", "*.*")])
        if not path:
            return
        try:
            self._current.save(path, "PNG")
        except Exception as exc:
            messagebox.showerror("保存失败", str(exc))
            return
        self.var_status.set(f"已保存：{path}")


def main_gui():
    root = tk.Tk()
    App(root)
    root.mainloop()


def main_cli():
    """用法：--cli <类型key> <内容> <输出.png>"""
    if len(sys.argv) < 5:
        print("用法：--cli <类型key> <内容> <输出.png>")
        print("可选类型key：", ", ".join(t[0] for t in TYPES))
        sys.exit(2)
    key, content, out = sys.argv[2], sys.argv[3], sys.argv[4]
    if key not in dict((t[0], None) for t in TYPES):
        print(f"未知类型：{key}")
        sys.exit(2)
    try:
        make_image(key, content).save(out, "PNG")
    except Exception as exc:
        print(f"失败：{exc}")
        sys.exit(1)
    print(f"已保存：{out}")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--cli":
        main_cli()
    else:
        main_gui()
