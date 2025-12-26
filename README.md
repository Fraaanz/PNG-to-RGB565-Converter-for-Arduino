# PNG to RGB565 .h Converter for Arduino

This Python script converts PNG/JPG/WebP images from the `input/` folder to RGB565 format and generates corresponding `.h` header files in the `output/` folder. These files can be directly used in Arduino projects to store images in flash memory.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Installation

If Python 3.9 or Pillow is not installed:

1. Install Homebrew (if not present): `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`
2. Set the PATH: `eval "$(/opt/homebrew/bin/brew shellenv)"`
3. Install Python 3.9: `brew install python@3.9`
4. Install Pillow: `python3.9 -m pip install pillow`

Note: On newer macOS versions, the default Python installation may cause issues – use Python 3.9 via Homebrew.

## Usage

Run the script with options:

```bash
python3.9 convert_png_to_h.py [options]
```

### Options:
- `--input DIR`: Input directory (default: `input`)
- `--output DIR`: Output directory (default: `output`)
- `--force-gray THR`: Snap near-gray pixels to exact gray (default: 6, 0 disables). Reduces color artifacts in grayscale images.
- `--grayscale`: Convert images to grayscale before RGB565 conversion. Ideal for monochrome UI elements to avoid "glitter pixels".
- `--bg RRGGBB`: Background color for flattening RGBA (default: 000000, black).
- `--premultiply`: Use premultiplied alpha flattening to reduce edge fringes.
- `--swap-bytes`: Byte-swap 16-bit RGB565 words (for displays needing `tft.setSwapBytes(true)`).

### Examples:
```bash
# Basic conversion
python3.9 convert_png_to_h.py

# For grayscale UI images with premultiplied alpha
python3.9 convert_png_to_h.py --grayscale --premultiply --bg 000000

# With byte swap for display compatibility
python3.9 convert_png_to_h.py --swap-bytes --force-gray 4

# For Elecrow 3.5″ ESP32 HMI touch display (320×480), integrated ESP32-WROVER-B with PSRAM, capacitive touchscreen, Arduino IDE 1.8.19, Espressif ESP32 core v2.0.3, Elecrow-modified TFT_eSPI library, UI assets in RGB565 (uint16_t) rendered via tft.pushImage().
python3.9 convert_png_to_h.py --input input --output output --force-gray 6 --bg 000000 --premultiply --swap-bytes
```

## Output Example

For `my_image.png`:
```c
#pragma once

#include <Arduino.h>

const uint16_t my_image_width = 100;
const uint16_t my_image_height = 50;
const uint16_t my_image[] PROGMEM = {
  0x0000, 0x0001, ...  // RGB565 data
};
```

## Usage in Arduino

1. Copy the generated `.h` file to your Arduino sketch folder.
2. Include the file: `#include "my_image.h"`
3. Use the arrays and constants, e.g., for drawing on a TFT display.

## Notes

- Supports PNG, JPG, JPEG, WebP.
- RGBA images are flattened to the specified background color (default: black).
- RGB565 is a 16-bit color format (5-bit red, 6-bit green, 5-bit blue).
- For large images, check your Arduino board's flash memory.
- Use `--grayscale` for monochrome images to avoid color artifacts.

## Troubleshooting

- **ImportError: No module named PIL**: Install Pillow with `python3.9 -m pip install pillow`.
- **SyntaxError**: Ensure Python 3.9 is used.
- **Glitter pixels**: Use `--grayscale` and adjust `--force-gray`.
- **Color issues**: Try `--swap-bytes` or check TFT_eSPI settings.

For more help or customizations, contact the developer.