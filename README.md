# Barcode Generator / 条码生成器

Windows barcode generator with 11 symbologies. Chinese and English editions, with ready-to-run exe builds and full Python source.

支持 11 种码制的 Windows 条码生成器，提供中文版与英文版，包含可直接运行的 exe 和完整 Python 源码。

## Supported symbologies / 支持的码制

| # | Type | Notes |
|---|------|-------|
| 1 | Code 128 | General / logistics, letters + digits + symbols |
| 2 | Code 39 | Industrial / asset tags |
| 3 | EAN-13 | Retail products, 12 digits (check digit auto) |
| 4 | EAN-8 | Small products, 7 digits |
| 5 | UPC-A | North American products, 11-12 digits |
| 6 | ITF-14 | Cartons / shipping, 13 digits |
| 7 | GS1-128 | Logistics units, e.g. `(01)01234567890128` |
| 8 | Codabar | Libraries / medical |
| 9 | ISBN | Books, 13 digits starting 978/979 |
| 10 | PZN | German pharmaceutical code, 6 digits |
| 11 | QR Code | Any text including Chinese and URLs |

## Downloads / 下载

- `BarcodeGenerator.exe` — Chinese UI edition / 中文版
- `BarcodeGenerator_EN.exe` — English UI edition / 英文版

Both are single-file PyInstaller builds: no Python installation required. First launch takes 2-3 seconds to self-extract.
两个 exe 均为单文件打包，无需安装 Python；首次启动需 2~3 秒解压。

## Build from source / 从源码构建

```bash
pip install python-barcode qrcode Pillow pyinstaller

# Chinese edition
pyinstaller --onefile --noconsole --name BarcodeGenerator ^
  --add-data "<python site-packages>/barcode/fonts;barcode/fonts" barcode_tool.py

# English edition
pyinstaller --onefile --noconsole --name BarcodeGenerator_EN ^
  --add-data "<python site-packages>/barcode/fonts;barcode/fonts" barcode_tool_en.py
```

Note: build with a Python that includes tkinter (the WorkBuddy managed Python does not).
注意：请使用带 tkinter 的 Python 打包（WorkBuddy 托管版 Python 不含 tkinter）。

## CLI usage / 命令行用法

```bash
barcode_tool.py --cli code128 ABC-123456 out.png
barcode_tool_en.py --cli qr "https://example.com Hello" out.png
```

Available type keys / 可用类型 key:
`code128, code39, ean13, ean8, upca, itf, gs1_128, codabar, isbn13, pzn, qr`

## License

MIT
