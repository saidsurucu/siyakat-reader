#!/usr/bin/env python3
"""
siyakat_image_prep.py — Paleographic Image Enhancer, 16-bit TIFF Safe Loader, Spread Splitter & Zone Slicer.

Zero NumPy dependency (pure Python stdlib + Pillow, plus optional PyMuPDF for .pdf input).

Features:
  - Safe 16-bit archival TIFF (`I`, `I;16`, `I;16B`, `F`) percentile linear normalization (prevents whiteout clipping!).
  - Automatic EXIF orientation fix for camera scans.
  - `--split-spread` : Detects binding gutter in double-page defter scans and splits into
                       `sag_varak_b` (right page, verify foliation) and `sol_varak_a` (left page, verify foliation).
  - `--deskew`       : Maximizes horizontal projection variance so stretched Siyakat `medd` bars align horizontally.
  - `--channel red`  : May reduce verso bleed-through on iron-gall ink manuscripts; `--bg-normalize` flattens stains.
  - `--raw`          : Skips every tonal change (channel, background, contrast, sharpening) for a faithful colour view.
  - `--rotate`       : Turns the output clockwise by 90/180/270 degrees, e.g. for notes written upside down.
  - Modes: `all` (overview + strips), `overview` (scaled 10%x10% grid), `strips` (horizontal bands),
           `columns` (vertical bands for multi-column Tahrir/Mevâcib/Cizye), `crop` (2.5x magnified percentage box).
"""

import argparse
import json
import math
import os
from PIL import Image, ImageMath, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


def _flat_data(im: Image.Image) -> list:
    fn = getattr(im, "get_flattened_data", None)
    return list(fn() if fn is not None else im.getdata())


def _normalize_high_bitdepth(img: Image.Image) -> Image.Image:
    """Safely rescales 16-bit / 32-bit / float grayscale TIFFs to 8-bit using 0.5%..99.5% percentiles."""
    # Sample at most 256 × 256 pixels instead of allocating Python objects
    # for every pixel of a high-resolution scan.
    work = img.convert("F")
    sample = work.resize((min(256, img.width), min(256, img.height)), Image.Resampling.NEAREST)
    vals = sorted(v for v in _flat_data(sample) if math.isfinite(v))
    if not vals:
        raise ValueError("No finite grayscale samples.")
    lo, hi = vals[int(len(vals) * .005)], vals[int(len(vals) * .995)]
    if lo == hi:
        lo, hi = work.getextrema()
    if lo == hi:
        return img.convert("L")
    scale = 255.0 / (hi - lo)
    return work.point(lambda v: v * scale - lo * scale).convert("L")


def load_page_image(path: str, page: int = 0, dpi: int = 240) -> Image.Image:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        try:
            import pymupdf as fitz
        except ImportError:
            try:
                import fitz
            except ImportError:
                raise RuntimeError("Reading .pdf requires pymupdf (`uv run --with pillow,pymupdf ...`).")
        with fitz.open(path) as doc:
            if not 0 <= page < len(doc):
                raise ValueError(f"Page {page} out of range (PDF has {len(doc)} pages, 0-indexed).")
            pix = doc[page].get_pixmap(dpi=dpi)
            return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    with Image.open(path) as source:
        n_frames = getattr(source, "n_frames", 1)
        if not 0 <= page < n_frames:
            raise ValueError(f"Frame {page} out of range ({n_frames} frames, 0-indexed).")
        source.seek(page)
        img = ImageOps.exif_transpose(source)
        if img.mode.startswith("I") or img.mode == "F":
            img = _normalize_high_bitdepth(img)
        if "A" in img.getbands() or "transparency" in img.info:
            rgba = img.convert("RGBA")
            paper = Image.new("RGB", rgba.size, "white")
            paper.paste(rgba, mask=rgba.getchannel("A"))
            return paper
        return img.convert("RGB")


def split_spread(img: Image.Image, gutter_pct=None) -> dict:
    """Estimate the dark binding gutter or use a manually verified cut."""
    w, h = img.size
    if w < 2:
        raise ValueError("Spread is too narrow to split.")
    if gutter_pct is not None:
        if not 0 < gutter_pct < 100:
            raise ValueError("--gutter-pct must be between 0 and 100.")
        cut = round(w * gutter_pct / 100)
    else:
        sw, sh = min(w, 800), min(h, 600)
        gray = ImageOps.grayscale(img).resize((sw, sh), Image.Resampling.BILINEAR)
        px = _flat_data(gray)
        center = sw // 2
        def score(x):
            ink = sum(px[y * sw + x] for y in range(sh // 12, sh - sh // 12))
            return ink, abs(x - center)
        x = min(range(int(sw * .38), int(sw * .62) + 1), key=score)
        cut = round(x * w / sw)
    cut = min(w - 1, max(1, cut))
    return {
        "gutter_x_pct": round(cut * 100.0 / w, 1),
        "sag_varak_b": img.crop((cut, 0, w, h)),
        "sol_varak_a": img.crop((0, 0, cut, h)),
    }


def deskew_image(img: Image.Image, max_deg: float = 4.5, step: float = 0.25):
    """Finds small skew angle maximizing horizontal row-mean variance (aligns horizontal Siyakat medd bars)."""
    scale = min(1.0, 450 / img.width, 900 / img.height)
    sw, sh = int(img.width * scale), int(img.height * scale)
    if min(sw, sh) < 12:
        return img, 0.0
    gray = ImageOps.grayscale(img).resize((sw, sh), Image.Resampling.BILINEAR)

    if gray.getextrema()[0] == gray.getextrema()[1]:
        return img, 0.0
    best_ang, best_var = 0.0, -1.0
    steps = int(round((2 * max_deg) / step)) + 1
    for idx in range(steps):
        ang = -max_deg + idx * step
        rot = gray.rotate(ang, resample=Image.Resampling.BILINEAR, fillcolor=255)
        px = _flat_data(rot)
        row_means = [sum(px[r * sw:(r + 1) * sw]) / sw for r in range(4, sh - 4)]
        if not row_means:
            continue
        mu = sum(row_means) / len(row_means)
        var = sum((m - mu) ** 2 for m in row_means) / len(row_means)
        if var > best_var or (var == best_var and abs(ang) < abs(best_ang)):
            best_var = var
            best_ang = ang

    if abs(best_ang) < 0.15:
        return img, 0.0
    corrected = img.rotate(best_ang, resample=Image.Resampling.BICUBIC, expand=True, fillcolor="white")
    return corrected, round(best_ang, 2)


def enhance_ink(img: Image.Image, contrast: float = 1.35, sharpness: float = 1.6,
                channel: str = "rgb", bg_normalize: bool = False) -> Image.Image:
    if channel == "red":
        r, _, _ = img.split()
        work = r.convert("RGB")
    elif channel == "gray":
        work = ImageOps.grayscale(img).convert("RGB")
    else:
        work = img.copy()

    if bg_normalize:
        g = ImageOps.grayscale(work)
        bg = g.filter(ImageFilter.GaussianBlur(radius=35))
        # Divide foreground by blurred local paper background to flatten stains/vignetting
        # Bound temporary integer buffers, even on large archival scans.
        normalized = Image.new("L", g.size)
        bg = bg.point(lambda p: max(25, p))
        for y in range(0, g.height, 256):
            box = (0, y, g.width, min(y + 256, g.height))
            tile = ImageMath.lambda_eval(lambda p: p["ink"] * 245 / p["paper"],
                                         ink=g.crop(box), paper=bg.crop(box))
            normalized.paste(tile.convert("L"), box)
        work = normalized.convert("RGB")

    work = ImageOps.autocontrast(work, cutoff=0.4)
    if contrast != 1.0:
        work = ImageEnhance.Contrast(work).enhance(contrast)
    if sharpness > 1.0:
        work = work.filter(ImageFilter.UnsharpMask(radius=1.4, percent=int((sharpness - 1.0) * 150), threshold=2))
    return work


_ROTATIONS = {90: Image.Transpose.ROTATE_270, 180: Image.Transpose.ROTATE_180, 270: Image.Transpose.ROTATE_90}


def rotate_clockwise(img: Image.Image, degrees: int = 0) -> Image.Image:
    """Lossless quarter turns, clockwise as seen on screen."""
    if degrees == 0:
        return img
    if degrees not in _ROTATIONS:
        raise ValueError("--rotate must be 0, 90, 180 or 270.")
    return img.transpose(_ROTATIONS[degrees])


def _load_font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def make_overview_grid(img: Image.Image, out_path: str, step_pct: int = 10, max_side: int = 2200) -> dict:
    orig_w, orig_h = img.size
    canvas = img.copy()
    if max(orig_w, orig_h) > max_side:
        scale = max_side / float(max(orig_w, orig_h))
        canvas = canvas.resize((max(1, int(orig_w * scale)), max(1, int(orig_h * scale))), Image.Resampling.LANCZOS)

    w, h = canvas.size
    draw = ImageDraw.Draw(canvas)
    fsize = max(16, min(36, w // 75))
    font = _load_font(fsize)
    box_w, box_h = int(fsize * 2.6), int(fsize * 1.35)

    for pct in range(step_pct, 100, step_pct):
        x = int(w * pct / 100.0)
        y = int(h * pct / 100.0)
        color = (210, 35, 35) if pct == 50 else (35, 105, 220)
        lw = 3 if pct == 50 else 1
        draw.line([(x, 0), (x, h)], fill=color, width=lw)
        draw.line([(0, y), (w, y)], fill=color, width=lw)

        draw.rectangle([x + 2, 2, x + box_w, 2 + box_h], fill=(255, 255, 225), outline=color)
        draw.text((x + 5, 3), f"x{pct}", fill=(15, 15, 140), font=font)
        draw.rectangle([2, y + 2, 2 + box_w, y + 2 + box_h], fill=(255, 255, 225), outline=color)
        draw.text((5, y + 3), f"y{pct}", fill=(140, 15, 15), font=font)

    canvas.save(out_path)
    return {"mode": "overview", "output": os.path.abspath(out_path), "overview_size": [w, h], "source_size": [orig_w, orig_h]}


def make_strips(img: Image.Image, out_dir: str, prefix: str, strips: int = 5, overlap: float = 0.15) -> dict:
    if not 1 <= strips <= img.height:
        raise ValueError("--strips must be between 1 and the image height.")
    w, h = img.size
    band_h = h / float(strips)
    pad = int(band_h * overlap)
    outputs = []
    for i in range(strips):
        y0 = max(0, i * h // strips - (pad if i > 0 else 0))
        y1 = min(h, (i + 1) * h // strips + (pad if i < strips - 1 else 0))
        out_file = os.path.join(out_dir, f"{prefix}_strip_{i+1:02d}_y{int(y0*100/h):02d}-{int(y1*100/h):02d}.png")
        img.crop((0, y0, w, y1)).save(out_file)
        outputs.append({"strip": i + 1, "y_pct": [round(y0 * 100 / h, 1), round(y1 * 100 / h, 1)], "path": os.path.abspath(out_file)})
    return {"mode": "strips", "count": len(outputs), "strips": outputs}


def make_columns(img: Image.Image, out_dir: str, prefix: str, columns: int = 3, overlap: float = 0.10) -> dict:
    """Slices right-to-left (RTL Ottoman column order: col 1 = rightmost!)."""
    if not 1 <= columns <= img.width:
        raise ValueError("--columns must be between 1 and the image width.")
    w, h = img.size
    band_w = w / float(columns)
    pad = int(band_w * overlap)
    outputs = []
    for rtl_idx in range(columns):
        # rtl_idx 0 = rightmost column
        ltr_i = columns - 1 - rtl_idx
        x0 = max(0, ltr_i * w // columns - (pad if ltr_i > 0 else 0))
        x1 = min(w, (ltr_i + 1) * w // columns + (pad if ltr_i < columns - 1 else 0))
        out_file = os.path.join(out_dir, f"{prefix}_rtl_col_{rtl_idx+1:02d}_x{int(x0*100/w):02d}-{int(x1*100/w):02d}.png")
        img.crop((x0, 0, x1, h)).save(out_file)
        outputs.append({"rtl_column": rtl_idx + 1, "x_pct": [round(x0 * 100 / w, 1), round(x1 * 100 / w, 1)], "path": os.path.abspath(out_file)})
    return {"mode": "columns_rtl", "count": len(outputs), "columns": outputs}


def make_crop(img: Image.Image, out_path: str, box_str: str, upscale: float = 2.5, rotate: int = 0) -> dict:
    parts = [float(v.strip()) for v in box_str.split(",")]
    if len(parts) != 4:
        raise ValueError("--box must have 4 comma-separated percentages 'x0,y0,x1,y1' in 0..100.")
    x0p, y0p, x1p, y1p = parts
    if not (0.0 <= x0p < x1p <= 100.0 and 0.0 <= y0p < y1p <= 100.0):
        raise ValueError(f"Invalid --box '{box_str}': require 0 <= x0 < x1 <= 100 and 0 <= y0 < y1 <= 100.")
    w, h = img.size
    x0, y0 = int(w * x0p / 100.0), int(h * y0p / 100.0)
    x1, y1 = max(x0 + 1, int(w * x1p / 100.0)), max(y0 + 1, int(h * y1p / 100.0))

    # The box is measured on the unrotated page, then the cut-out is turned.
    crop = rotate_clockwise(img.crop((x0, y0, x1, y1)), rotate)
    if not math.isfinite(upscale) or upscale <= 0:
        raise ValueError("--upscale must be positive.")
    if upscale != 1.0:
        crop = crop.resize((max(1, int(crop.width * upscale)), max(1, int(crop.height * upscale))), Image.Resampling.LANCZOS)
    crop.save(out_path)
    return {"mode": "crop", "box_pct": [x0p, y0p, x1p, y1p], "upscale": upscale, "rotate_deg": rotate, "output": os.path.abspath(out_path), "size": [crop.width, crop.height]}


def main():
    ap = argparse.ArgumentParser(description="Prepare, deskew, split, grid, slice, and magnify Ottoman Siyakat scans.")
    ap.add_argument("input", help="Path to input image (.png/.jpg/.tif/.tiff) or .pdf")
    ap.add_argument("--out-dir", default=".", help="Output directory")
    ap.add_argument("--mode", choices=["all", "overview", "strips", "columns", "crop"], default="all")
    ap.add_argument("--page", type=int, default=0, help="0-indexed page/frame number for TIFF/PDF")
    ap.add_argument("--dpi", type=int, default=240, help="Render DPI for PDF input (default: 240)")
    ap.add_argument("--split-spread", choices=["none", "right", "left", "both"], default="none",
                    help="Split double-page defter spread: 'right' (sag_varak_b, read 1st), 'left' (sol_varak_a, read 2nd), or 'both'")
    ap.add_argument("--gutter-pct", type=float, help="Manual spread cut as a percentage from the left edge")
    ap.add_argument("--deskew", action="store_true", help="Auto-correct page rotation skew (-4.5..+4.5 deg)")
    ap.add_argument("--strips", type=int, default=5, help="Horizontal strip count (default: 5)")
    ap.add_argument("--columns", type=int, default=3, help="RTL vertical column count for --mode columns (default: 3)")
    ap.add_argument("--overlap", type=float, default=0.15, help="Fractional overlap (default: 0.15)")
    ap.add_argument("--box", help="Percentage bounding box 'x0,y0,x1,y1' (0..100) for --mode crop")
    ap.add_argument("--upscale", type=float, default=2.5, help="Magnification for --mode crop (default: 2.5)")
    ap.add_argument("--max-side", type=int, default=2200, help="Max pixel dimension for overview grid (default: 2200)")
    ap.add_argument("--channel", choices=["rgb", "gray", "red"], default="rgb", help="'red' suppresses verso ink bleed-through")
    ap.add_argument("--bg-normalize", action="store_true", help="Flatten uneven paper illumination / stains")
    ap.add_argument("--raw", action="store_true",
                    help="Keep original colours: skip channel, background, contrast and sharpening steps")
    ap.add_argument("--rotate", type=int, choices=[0, 90, 180, 270], default=0,
                    help="Clockwise turn of the output. In crop mode --box is measured before turning")
    ap.add_argument("--contrast", type=float, default=1.35)
    ap.add_argument("--sharpness", type=float, default=1.6)
    args = ap.parse_args()

    if not 0 <= args.overlap < 1 or args.dpi < 1 or args.max_side < 1:
        ap.error("Require 0 <= overlap < 1 and positive dpi, max-side.")
    if args.gutter_pct is not None and args.split_spread == "none":
        ap.error("--gutter-pct requires --split-spread.")
    if args.raw and (args.channel != "rgb" or args.bg_normalize):
        ap.error("--raw cannot be combined with --channel or --bg-normalize.")
    if args.mode == "crop" and not args.box:
        ap.error("--mode crop requires --box x0,y0,x1,y1.")
    try:
        process(args)
    except (OSError, ValueError, RuntimeError, OverflowError) as exc:
        ap.error(str(exc))


def process(args):
    os.makedirs(args.out_dir, exist_ok=True)
    base_stem = os.path.splitext(os.path.basename(args.input))[0] + f"_p{args.page}"
    raw_img = load_page_image(args.input, page=args.page, dpi=args.dpi)

    targets = []
    gutter_pct = None
    if args.split_spread != "none":
        sp = split_spread(raw_img, args.gutter_pct)
        gutter_pct = sp["gutter_x_pct"]
        if args.split_spread in ("right", "both"):
            targets.append((f"{base_stem}_1_sag_varak_b", sp["sag_varak_b"]))
        if args.split_spread in ("left", "both"):
            targets.append((f"{base_stem}_2_sol_varak_a", sp["sol_varak_a"]))
    else:
        targets.append((base_stem, raw_img))

    report = {
        "input": os.path.abspath(args.input),
        "page": args.page,
        "dpi": args.dpi if args.input.lower().endswith(".pdf") else None,
        "raw": args.raw,
        "rotate_deg": args.rotate,
        "channel": args.channel,
        "bg_normalize": args.bg_normalize,
        "original_size": list(raw_img.size),
        "split_spread": args.split_spread,
        "gutter_x_pct": gutter_pct,
        "folios": [],
    }

    for stem, folio_raw in targets:
        deskew_ang = 0.0
        if args.deskew:
            folio_raw, deskew_ang = deskew_image(folio_raw)
        if args.raw:
            enh = folio_raw
            stem += "_raw"
        else:
            enh = enhance_ink(folio_raw, contrast=args.contrast, sharpness=args.sharpness,
                              channel=args.channel, bg_normalize=args.bg_normalize)
        if args.rotate:
            stem += f"_rot{args.rotate}"
            if args.mode != "crop":
                enh = rotate_clockwise(enh, args.rotate)
        f_rep = {"folio": stem, "size": list(enh.size), "deskew_deg": deskew_ang, "outputs": []}

        if args.mode in ("all", "overview"):
            ov_path = os.path.join(args.out_dir, f"{stem}_overview_grid.png")
            f_rep["outputs"].append(make_overview_grid(enh, ov_path, max_side=args.max_side))
        if args.mode in ("all", "strips"):
            f_rep["outputs"].append(make_strips(enh, args.out_dir, stem, strips=args.strips, overlap=args.overlap))
        if args.mode == "columns":
            f_rep["outputs"].append(make_columns(enh, args.out_dir, stem, columns=args.columns, overlap=args.overlap))
        if args.mode == "crop":
            tag = args.box.replace(",", "_").replace(".", "p")
            cr_path = os.path.join(args.out_dir, f"{stem}_crop_{tag}.png")
            f_rep["outputs"].append(make_crop(enh, cr_path, args.box, upscale=args.upscale, rotate=args.rotate))
        report["folios"].append(f_rep)

    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
