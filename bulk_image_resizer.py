import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
from pathlib import Path

try:
    from PIL import Image, ImageFilter, ImageEnhance
except ImportError:
    import subprocess, sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow"])
    from PIL import Image, ImageFilter, ImageEnhance

# ─────────────────────────────────────────────
#  COLORS & FONTS
# ─────────────────────────────────────────────
BG       = "#0d0f14"
SURFACE  = "#161a23"
CARD     = "#1e2330"
ACCENT   = "#00e5ff"
ACCENT2  = "#7c3aed"
SUCCESS  = "#22c55e"
WARNING  = "#f59e0b"
ERROR    = "#ef4444"
TEXT     = "#e2e8f0"
MUTED    = "#64748b"

FONT_TITLE  = ("Courier New", 22, "bold")
FONT_LABEL  = ("Courier New", 10)
FONT_BOLD   = ("Courier New", 10, "bold")
FONT_SMALL  = ("Courier New", 9)
FONT_MONO   = ("Courier New", 9)

# ─────────────────────────────────────────────
#  MAIN APP
# ─────────────────────────────────────────────
class BulkImageResizer:
    def __init__(self, root):
        self.root = root
        self.root.title("⚡ BulkPixel — Image Resizer")
        self.root.geometry("820x720")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)

        self.image_files   = []
        self.output_folder = tk.StringVar(value="")
        self.mode          = tk.StringVar(value="percentage")
        self.pct           = tk.IntVar(value=200)
        self.custom_w      = tk.IntVar(value=1920)
        self.custom_h      = tk.IntVar(value=1080)
        self.keep_aspect   = tk.BooleanVar(value=True)
        self.out_format    = tk.StringVar(value="Same as input")
        self.quality       = tk.IntVar(value=95)
        self.sharpen       = tk.BooleanVar(value=True)
        self.resampling    = tk.StringVar(value="LANCZOS")
        self.processing    = False

        self._build_ui()

    # ──────────────── UI BUILD ────────────────
    def _build_ui(self):
        # Header
        hdr = tk.Frame(self.root, bg=BG)
        hdr.pack(fill="x", padx=24, pady=(20, 0))

        tk.Label(hdr, text="⚡ BULKPIXEL", font=FONT_TITLE,
                 bg=BG, fg=ACCENT).pack(side="left")
        tk.Label(hdr, text="  // bulk image resizer & upscaler",
                 font=FONT_SMALL, bg=BG, fg=MUTED).pack(side="left", pady=6)

        sep = tk.Frame(self.root, bg=ACCENT, height=1)
        sep.pack(fill="x", padx=24, pady=(8, 16))

        # Main layout
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=24)

        left  = tk.Frame(body, bg=BG)
        right = tk.Frame(body, bg=BG)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        right.pack(side="right", fill="both", expand=True)

        self._build_file_panel(left)
        self._build_settings_panel(right)
        self._build_bottom()

    def _card(self, parent, title):
        wrap = tk.Frame(parent, bg=CARD, bd=0, highlightthickness=1,
                        highlightbackground=ACCENT2)
        wrap.pack(fill="x", pady=(0, 12))
        tk.Label(wrap, text=f"  {title}", font=FONT_BOLD,
                 bg=CARD, fg=ACCENT, anchor="w").pack(fill="x", pady=(8, 0), padx=8)
        tk.Frame(wrap, bg=ACCENT2, height=1).pack(fill="x", padx=8, pady=(4, 8))
        inner = tk.Frame(wrap, bg=CARD)
        inner.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        return inner

    # ──── File Panel ────
    def _build_file_panel(self, parent):
        c = self._card(parent, "01 // SELECT IMAGES")

        btn_frame = tk.Frame(c, bg=CARD)
        btn_frame.pack(fill="x", pady=(0, 8))

        self._btn(btn_frame, "＋ Add Images", self._add_files,
                  ACCENT2).pack(side="left", padx=(0, 6))
        self._btn(btn_frame, "＋ Add Folder", self._add_folder,
                  ACCENT2).pack(side="left", padx=(0, 6))
        self._btn(btn_frame, "✕ Clear All", self._clear_files,
                  ERROR, small=True).pack(side="right")

        list_frame = tk.Frame(c, bg="#111520", highlightthickness=1,
                              highlightbackground=MUTED)
        list_frame.pack(fill="both", expand=True)

        scroll = tk.Scrollbar(list_frame, bg=CARD, troughcolor=BG,
                              activebackground=ACCENT)
        self.file_list = tk.Listbox(list_frame, bg="#111520", fg=TEXT,
                                    font=FONT_MONO, selectmode="extended",
                                    bd=0, highlightthickness=0,
                                    selectbackground=ACCENT2,
                                    activestyle="none",
                                    yscrollcommand=scroll.set, height=10)
        scroll.config(command=self.file_list.yview)
        scroll.pack(side="right", fill="y")
        self.file_list.pack(fill="both", expand=True, padx=4, pady=4)

        self.count_lbl = tk.Label(c, text="0 files selected",
                                  font=FONT_SMALL, bg=CARD, fg=MUTED)
        self.count_lbl.pack(anchor="w", pady=(4, 0))

        # Output folder
        c2 = self._card(parent, "02 // OUTPUT FOLDER")
        row = tk.Frame(c2, bg=CARD)
        row.pack(fill="x")
        self.out_entry = tk.Entry(row, textvariable=self.output_folder,
                                  bg="#111520", fg=TEXT, font=FONT_MONO,
                                  insertbackground=ACCENT, bd=0,
                                  highlightthickness=1,
                                  highlightbackground=MUTED)
        self.out_entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 6))
        self._btn(row, "Browse", self._pick_output, ACCENT2,
                  small=True).pack(side="right")

    # ──── Settings Panel ────
    def _build_settings_panel(self, parent):
        c = self._card(parent, "03 // RESIZE MODE")

        modes = [("Percentage  (upscale/downscale)", "percentage"),
                 ("Custom Width × Height",           "custom")]
        for txt, val in modes:
            rb = tk.Radiobutton(c, text=txt, variable=self.mode, value=val,
                                bg=CARD, fg=TEXT, selectcolor=ACCENT2,
                                activebackground=CARD, font=FONT_LABEL,
                                command=self._toggle_mode)
            rb.pack(anchor="w", pady=2)

        # Percentage row
        self.pct_frame = tk.Frame(c, bg=CARD)
        self.pct_frame.pack(fill="x", pady=(6, 0))
        tk.Label(self.pct_frame, text="Scale %:", bg=CARD, fg=MUTED,
                 font=FONT_LABEL).pack(side="left")
        self.pct_slider = ttk.Scale(self.pct_frame, from_=10, to=800,
                                    orient="horizontal",
                                    variable=self.pct,
                                    command=self._update_pct_label)
        self.pct_slider.pack(side="left", fill="x", expand=True, padx=8)
        self.pct_val_lbl = tk.Label(self.pct_frame, text="200%",
                                    bg=CARD, fg=ACCENT, font=FONT_BOLD, width=5)
        self.pct_val_lbl.pack(side="left")

        # Custom size row
        self.custom_frame = tk.Frame(c, bg=CARD)
        tk.Label(self.custom_frame, text="W:", bg=CARD, fg=MUTED,
                 font=FONT_LABEL).pack(side="left")
        tk.Entry(self.custom_frame, textvariable=self.custom_w, width=6,
                 bg="#111520", fg=TEXT, font=FONT_MONO, bd=0,
                 highlightthickness=1, highlightbackground=MUTED,
                 insertbackground=ACCENT).pack(side="left", padx=(2, 10), ipady=4)
        tk.Label(self.custom_frame, text="H:", bg=CARD, fg=MUTED,
                 font=FONT_LABEL).pack(side="left")
        tk.Entry(self.custom_frame, textvariable=self.custom_h, width=6,
                 bg="#111520", fg=TEXT, font=FONT_MONO, bd=0,
                 highlightthickness=1, highlightbackground=MUTED,
                 insertbackground=ACCENT).pack(side="left", padx=2, ipady=4)
        tk.Checkbutton(self.custom_frame, text="Keep Aspect",
                       variable=self.keep_aspect, bg=CARD, fg=TEXT,
                       selectcolor=ACCENT2, activebackground=CARD,
                       font=FONT_SMALL).pack(side="left", padx=10)

        # Quality
        c2 = self._card(parent, "04 // QUALITY & FORMAT")
        tk.Label(c2, text="JPEG Quality:", bg=CARD, fg=MUTED,
                 font=FONT_LABEL).pack(anchor="w")
        q_row = tk.Frame(c2, bg=CARD)
        q_row.pack(fill="x", pady=(2, 8))
        ttk.Scale(q_row, from_=10, to=100, orient="horizontal",
                  variable=self.quality,
                  command=self._update_q_label).pack(side="left", fill="x",
                                                      expand=True)
        self.q_lbl = tk.Label(q_row, text="95", bg=CARD, fg=ACCENT,
                              font=FONT_BOLD, width=4)
        self.q_lbl.pack(side="left")

        tk.Label(c2, text="Output Format:", bg=CARD, fg=MUTED,
                 font=FONT_LABEL).pack(anchor="w")
        fmts = ["Same as input", "JPEG", "PNG", "WEBP", "TIFF", "BMP"]
        fmt_cb = ttk.Combobox(c2, textvariable=self.out_format, values=fmts,
                              state="readonly", font=FONT_MONO)
        fmt_cb.pack(fill="x", pady=(2, 8))

        tk.Label(c2, text="Resampling Filter:", bg=CARD, fg=MUTED,
                 font=FONT_LABEL).pack(anchor="w")
        filters = ["LANCZOS", "BICUBIC", "BILINEAR", "NEAREST"]
        ttk.Combobox(c2, textvariable=self.resampling, values=filters,
                     state="readonly", font=FONT_MONO).pack(fill="x", pady=(2, 8))

        tk.Checkbutton(c2, text="Apply Sharpen after upscale",
                       variable=self.sharpen, bg=CARD, fg=TEXT,
                       selectcolor=ACCENT2, activebackground=CARD,
                       font=FONT_LABEL).pack(anchor="w")

        self._toggle_mode()

    # ──── Bottom Bar ────
    def _build_bottom(self):
        bot = tk.Frame(self.root, bg=BG)
        bot.pack(fill="x", padx=24, pady=(8, 0))

        tk.Frame(bot, bg=MUTED, height=1).pack(fill="x", pady=(0, 12))

        # Progress
        self.progress_var = tk.DoubleVar()
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Neon.Horizontal.TProgressbar",
                        troughcolor=CARD, background=ACCENT,
                        lightcolor=ACCENT, darkcolor=ACCENT2, bordercolor=BG)
        self.progress = ttk.Progressbar(bot, variable=self.progress_var,
                                        maximum=100,
                                        style="Neon.Horizontal.TProgressbar")
        self.progress.pack(fill="x", pady=(0, 8))

        self.status_lbl = tk.Label(bot, text="Ready — add images and configure settings",
                                   font=FONT_SMALL, bg=BG, fg=MUTED, anchor="w")
        self.status_lbl.pack(fill="x", pady=(0, 8))

        btn_row = tk.Frame(bot, bg=BG)
        btn_row.pack(fill="x", pady=(0, 16))

        self.run_btn = self._btn(btn_row, "▶  PROCESS IMAGES", self._start_processing,
                                 ACCENT, text_color=BG, big=True)
        self.run_btn.pack(side="left", padx=(0, 10))

        self._btn(btn_row, "Open Output Folder", self._open_output,
                  MUTED, small=True).pack(side="left")

    # ──────────── Helpers ────────────
    def _btn(self, parent, text, cmd, color, text_color=None, small=False, big=False):
        font = FONT_SMALL if small else (FONT_BOLD if big else FONT_LABEL)
        pad  = (6, 4) if small else (14, 8) if big else (10, 6)
        tc   = text_color or color if big else TEXT
        b = tk.Button(parent, text=text, command=cmd, bg=color, fg=tc,
                      font=font, bd=0, padx=pad[0], pady=pad[1],
                      activebackground=color, activeforeground=tc,
                      cursor="hand2", relief="flat")
        return b

    def _toggle_mode(self):
        if self.mode.get() == "percentage":
            self.pct_frame.pack(fill="x", pady=(6, 0))
            self.custom_frame.pack_forget()
        else:
            self.custom_frame.pack(fill="x", pady=(6, 0))
            self.pct_frame.pack_forget()

    def _update_pct_label(self, _=None):
        self.pct_val_lbl.config(text=f"{int(self.pct.get())}%")

    def _update_q_label(self, _=None):
        self.q_lbl.config(text=str(int(self.quality.get())))

    def _status(self, msg, color=MUTED):
        self.status_lbl.config(text=msg, fg=color)
        self.root.update_idletasks()

    # ──────────── File ops ────────────
    def _add_files(self):
        files = filedialog.askopenfilenames(
            title="Select Images",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.webp *.tiff *.bmp *.gif"),
                       ("All", "*.*")])
        for f in files:
            if f not in self.image_files:
                self.image_files.append(f)
                self.file_list.insert("end", f"  {Path(f).name}")
        self._update_count()

    def _add_folder(self):
        folder = filedialog.askdirectory(title="Select Folder with Images")
        if not folder:
            return
        exts = {".jpg", ".jpeg", ".png", ".webp", ".tiff", ".bmp", ".gif"}
        for f in sorted(Path(folder).iterdir()):
            if f.suffix.lower() in exts and str(f) not in self.image_files:
                self.image_files.append(str(f))
                self.file_list.insert("end", f"  {f.name}")
        self._update_count()

    def _clear_files(self):
        self.image_files.clear()
        self.file_list.delete(0, "end")
        self._update_count()

    def _update_count(self):
        n = len(self.image_files)
        self.count_lbl.config(text=f"{n} file{'s' if n != 1 else ''} selected",
                               fg=ACCENT if n else MUTED)

    def _pick_output(self):
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            self.output_folder.set(folder)

    def _open_output(self):
        folder = self.output_folder.get()
        if folder and os.path.exists(folder):
            os.startfile(folder) if os.name == "nt" else os.system(f'xdg-open "{folder}"')

    # ──────────── Processing ────────────
    def _start_processing(self):
        if self.processing:
            return
        if not self.image_files:
            messagebox.showwarning("No Images", "Please add images first!")
            return
        out = self.output_folder.get().strip()
        if not out:
            messagebox.showwarning("No Output", "Please select an output folder!")
            return
        os.makedirs(out, exist_ok=True)
        self.processing = True
        self.run_btn.config(text="⏳ Processing...", state="disabled", bg=MUTED)
        threading.Thread(target=self._process_all, daemon=True).start()

    def _get_filter(self):
        mapping = {
            "LANCZOS":  Image.LANCZOS,
            "BICUBIC":  Image.BICUBIC,
            "BILINEAR": Image.BILINEAR,
            "NEAREST":  Image.NEAREST,
        }
        return mapping.get(self.resampling.get(), Image.LANCZOS)

    def _process_all(self):
        total   = len(self.image_files)
        success = 0
        errors  = []
        filt    = self._get_filter()

        for i, path in enumerate(self.image_files, 1):
            pct = (i / total) * 100
            self.progress_var.set(pct)
            name = Path(path).name
            self._status(f"[{i}/{total}] Processing: {name}", ACCENT)

            try:
                img = Image.open(path).convert("RGBA")
                ow, oh = img.size

                # Resize
                if self.mode.get() == "percentage":
                    scale = self.pct.get() / 100.0
                    nw, nh = int(ow * scale), int(oh * scale)
                else:
                    nw, nh = self.custom_w.get(), self.custom_h.get()
                    if self.keep_aspect.get():
                        ratio = min(nw / ow, nh / oh)
                        nw, nh = int(ow * ratio), int(oh * ratio)

                img = img.resize((nw, nh), filt)

                # Sharpen after upscale
                if self.sharpen.get() and (nw > ow or nh > oh):
                    img = img.filter(ImageFilter.UnsharpMask(radius=1.5,
                                                              percent=120,
                                                              threshold=3))

                # Format
                fmt_choice = self.out_format.get()
                src_ext    = Path(path).suffix.lower()
                if fmt_choice == "Same as input":
                    ext = src_ext
                    fmt = ext.lstrip(".").upper()
                    if fmt == "JPG":
                        fmt = "JPEG"
                else:
                    fmt = fmt_choice
                    ext_map = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp",
                               "TIFF": ".tiff", "BMP": ".bmp"}
                    ext = ext_map.get(fmt, ".png")

                # Convert for JPEG/BMP (no alpha)
                if fmt in ("JPEG", "BMP"):
                    img = img.convert("RGB")

                stem    = Path(path).stem
                outpath = os.path.join(self.output_folder.get(),
                                       f"{stem}_resized{ext}")
                save_args = {}
                if fmt == "JPEG":
                    save_args["quality"]    = int(self.quality.get())
                    save_args["subsampling"] = 0
                elif fmt == "PNG":
                    save_args["compress_level"] = 1    # fast + decent
                elif fmt == "WEBP":
                    save_args["quality"] = int(self.quality.get())
                    save_args["method"]  = 6

                img.save(outpath, fmt, **save_args)
                success += 1

            except Exception as e:
                errors.append(f"{name}: {e}")

        self.progress_var.set(100)
        self.processing = False
        self.run_btn.config(text="▶  PROCESS IMAGES", state="normal", bg=ACCENT)

        if errors:
            self._status(f"Done: {success}/{total} OK, {len(errors)} failed", WARNING)
            messagebox.showwarning("Errors", "\n".join(errors[:10]))
        else:
            self._status(f"✓ All {success} images processed successfully!", SUCCESS)
            messagebox.showinfo("Done!",
                                f"✓ {success} images processed!\n\nSaved to:\n{self.output_folder.get()}")

# ─────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = BulkImageResizer(root)
    root.mainloop()
