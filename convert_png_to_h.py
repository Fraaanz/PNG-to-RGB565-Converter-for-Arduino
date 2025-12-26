#!/usr/bin/env python3
import os
import argparse
from PIL import Image

def rgb565(r, g, b):
    r5 = (r >> 3) & 0x1F
    g6 = (g >> 2) & 0x3F
    b5 = (b >> 3) & 0x1F
    return (r5 << 11) | (g6 << 5) | b5

def parse_hex_rgb(s):
    s = s.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError("bg color must be RRGGBB")
    return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))

def force_near_gray(r, g, b, thr):
    # If pixel is near-gray -> snap to exact gray
    mx = max(r, g, b)
    mn = min(r, g, b)
    if (mx - mn) <= thr:
        y = (r + g + b) // 3
        return y, y, y
    return r, g, b

def flatten_rgba(img, bg_rgb=(0,0,0), premultiply=False):
    # Flatten RGBA to RGB on background color.
    # premultiply=True can reduce color fringes at edges.
    if img.mode != "RGBA":
        return img.convert("RGB")

    if not premultiply:
        bg = Image.new("RGBA", img.size, bg_rgb + (255,))
        out = Image.alpha_composite(bg, img).convert("RGB")
        return out

    # Premultiply variant: RGB * alpha + bg*(1-alpha)
    # (Pillow does this internally too, but here explicitly for clean edges)
    src = img.getdata()
    out = Image.new("RGB", img.size)
    out_pixels = []
    br, bg, bb = bg_rgb
    for r,g,b,a in src:
        af = a / 255.0
        rr = int(r * af + br * (1 - af) + 0.5)
        gg = int(g * af + bg * (1 - af) + 0.5)
        bb2 = int(b * af + bb * (1 - af) + 0.5)
        out_pixels.append((rr, gg, bb2))
    out.putdata(out_pixels)
    return out

def convert_images_to_h(input_dir, output_dir, swap_bytes=False,
                        force_gray_thr=6, bg_rgb=(0,0,0), premultiply=False, grayscale=False):
    os.makedirs(output_dir, exist_ok=True)

    for filename in os.listdir(input_dir):
        if not filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
            continue

        img_path = os.path.join(input_dir, filename)
        base_name = os.path.splitext(filename)[0]
        sanitized_name = base_name.lower().replace(' ', '_').replace('-', '_')
        h_filename = sanitized_name + '.h'
        h_path = os.path.join(output_dir, h_filename)

        img = Image.open(img_path)

        # UI rule: always convert to RGB, flatten alpha cleanly
        if img.mode == 'RGBA':
            img = flatten_rgba(img, bg_rgb=bg_rgb, premultiply=premultiply)
        else:
            img = img.convert('RGB')

        # Grayscale if requested
        if grayscale:
            img = img.convert('L').convert('RGB')

        width, height = img.size
        pixels = list(img.getdata())

        rgb565_data = []
        for r, g, b in pixels:
            # UI rule: Near-gray snap to prevent colorful 'glitter pixels'
            if force_gray_thr is not None and force_gray_thr >= 0:
                r, g, b = force_near_gray(r, g, b, force_gray_thr)

            rgb565_data.append(rgb565(r, g, b))

        # Byte swap optional (if you want to work without tft.setSwapBytes later)
        if swap_bytes:
            rgb565_data = [(val >> 8) | ((val & 0xFF) << 8) for val in rgb565_data]

        h_content = f'''#pragma once
#include <Arduino.h>

const uint16_t {sanitized_name}_width = {width};
const uint16_t {sanitized_name}_height = {height};

const uint16_t {sanitized_name}[] PROGMEM = {{
'''

        for i in range(0, len(rgb565_data), width):
            row = rgb565_data[i:i+width]
            h_content += '  ' + ', '.join(f'0x{val:04X}' for val in row) + ',\n'

        h_content = h_content.rstrip(',\n') + '\n};\n'

        with open(h_path, 'w') as f:
            f.write(h_content)

        total_bytes = width * height * 2
        print(f'Converted {filename} -> {h_filename}  ({width}x{height}, {total_bytes} bytes)')

def main():
    p = argparse.ArgumentParser("UI/icon RGB565 converter for Arduino/TFT_eSPI")
    p.add_argument('--input', default='input')
    p.add_argument('--output', default='output')

    # UI-Optionen
    p.add_argument('--force-gray', type=int, default=6,
                   help='Snap near-gray pixels to exact gray. 0 disables. Typical: 4..10')
    p.add_argument('--grayscale', action='store_true',
                   help='Convert image to grayscale before RGB565 conversion')
    p.add_argument('--bg', default='000000',
                   help='Background color (RRGGBB) used when flattening RGBA (default black)')
    p.add_argument('--premultiply', action='store_true',
                   help='Use premultiplied alpha flattening (reduces edge fringes)')

    # Output-Option
    p.add_argument('--swap-bytes', action='store_true',
                   help='Byte-swap each RGB565 word in output array')

    args = p.parse_args()

    bg_rgb = parse_hex_rgb(args.bg)
    force_thr = None if args.force_gray is None else (None if args.force_gray < 0 else args.force_gray)
    if force_thr == 0:
        force_thr = None  # 0 => aus

    convert_images_to_h(
        args.input,
        args.output,
        swap_bytes=args.swap_bytes,
        force_gray_thr=force_thr if force_thr is not None else -1,
        bg_rgb=bg_rgb,
        premultiply=args.premultiply,
        grayscale=args.grayscale
    )

if __name__ == '__main__':
    main()