# ⚡ BulkPixel — Bulk Image Resizer & Upscaler

> A free, offline, no-API desktop tool to resize and upscale hundreds of images at once — with high quality output.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Mac-lightgrey?style=flat-square)
![Dependencies](https://img.shields.io/badge/Dependencies-Pillow%20only-orange?style=flat-square)

---

## 🖼️ What is BulkPixel?

BulkPixel is a simple yet powerful **desktop GUI tool** built with Python.  
It lets you **resize, upscale, or downscale bulk images** in one click — completely offline, completely free, no AI API required.

Perfect for:
- Photographers resizing batches of photos
- Developers preparing assets in multiple resolutions
- Designers converting image formats in bulk
- Anyone who needs fast, high-quality bulk image processing

---

## ✨ Features

- ✅ **Bulk Processing** — Add hundreds of images or an entire folder at once
- ✅ **Two Resize Modes** — Percentage scale (e.g. 200% = 2x upscale) or Custom W×H
- ✅ **Keep Aspect Ratio** — Auto-maintains proportions in custom mode
- ✅ **High Quality Resampling** — Lanczos, Bicubic, Bilinear, Nearest filters
- ✅ **Auto Sharpen** — Applies Unsharp Mask after upscale to reduce blur
- ✅ **Multi-Format Output** — Save as JPG, PNG, WebP, TIFF, or BMP
- ✅ **JPEG Quality Control** — Slider from 10–100 (95+ recommended for high quality)
- ✅ **Real-time Progress Bar** — See exactly what's processing
- ✅ **100% Offline** — No internet, no API, no subscriptions
- ✅ **Lightweight** — Only one external dependency (Pillow)

---

## 📦 Installation

### 1. Clone the repo
```bash
git clone https://github.com/yourusername/bulkpixel.git
cd bulkpixel
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
python bulk_image_resizer.py
```

> **Note:** `tkinter` comes pre-installed with Python. If missing on Linux:
> ```bash
> sudo apt install python3-tk
> ```

---

## 🖥️ Requirements

| Requirement | Version |
|-------------|---------|
| Python      | 3.8+    |
| Pillow      | 10.0.0+ |
| tkinter     | Built-in |

---

## 🚀 How to Use

1. **Add Images** — Click `+ Add Images` to select files, or `+ Add Folder` to load an entire folder
2. **Set Output Folder** — Choose where processed images will be saved
3. **Choose Resize Mode:**
   - `Percentage` — Enter scale % (e.g. 200 for 2x upscale, 50 for half size)
   - `Custom W×H` — Enter exact pixel dimensions
4. **Configure Quality:**
   - Select resampling filter (`LANCZOS` = best quality)
   - Set JPEG quality (95+ = high quality)
   - Enable `Sharpen after upscale` for crisp results
5. **Click `▶ PROCESS IMAGES`** — Done!

Output files are saved as `originalname_resized.ext` in your chosen folder.

---

## 📁 Project Structure

```
bulkpixel/
│
├── bulk_image_resizer.py   # Main application
├── requirements.txt        # Dependencies
└── README.md               # This file
```

---

## 🔧 Supported Formats

| Input | Output |
|-------|--------|
| JPG / JPEG | JPG / JPEG |
| PNG | PNG |
| WebP | WebP |
| TIFF | TIFF |
| BMP | BMP |
| GIF (static) | Any above |

---

## 💡 Tips for Best Quality

- Use **LANCZOS** filter for upscaling — it gives the sharpest results
- Keep **JPEG Quality at 92–95** for high quality without huge file sizes
- Enable **Sharpen after upscale** to recover fine detail
- Use **PNG** output for lossless quality (no compression artifacts)
- Use **WebP** for best size-to-quality ratio for web use

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 🙌 Contributing

Pull requests welcome! If you find a bug or want a new feature, open an issue.

---

> Built with ❤️ using Python + Pillow + Tkinter
