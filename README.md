# Stack-Motion-Frames: an Image Overlay Tool

A Python utility to overlay multiple images into a single composite image.

## Features

- **Automatic sorting**: Images are sorted by filename before processing
- **Average compositing**: Non-last frames are averaged before the final moving pixels are placed on top
- **Static reference support**: An optional `static.*` image is used as the clean reference for motion detection and stronger trails
- **Auto-resizing**: All images are automatically resized to match the first image's dimensions
- **Error handling**: Gracefully handles missing files and image loading errors

## Installation

1. Create a virtual environment:
```bash
python3 -m venv .venv
```

2. Activate the virtual environment:
```bash
source .venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Place your images in `data/frames/` directory and run:

```bash
python overlay_images.py
```

This will create an `output.png` with all images blended using the default 'average' mode.

### Static Reference Image

If the input directory contains an image named `static` with any supported extension, such as `static.png`, `static.jpg`, or `STATIC.jpeg`, it is treated as the clean static reference instead of a motion frame.

The static reference is used to:

- Amplify motion trails from the non-last frames against the clean background
- Detect moving pixels in the last frame so they can be placed on top of the blended result

If no `static.*` image is present, the script still runs. It estimates the reference from the input frames instead.

### Custom Input/Output

```bash
python overlay_images.py <input_directory> <output_file>
```

### Examples

Overlay images from a custom directory:
```bash
python overlay_images.py ./data/frames result.png
```

## Requirements

- Python 3.7+
- Pillow (PIL) - Image processing
- NumPy - Array operations

## Example Workflow

1. Place images in `data/frames/`:
   ```
   data/frames/
   ├── frame_001.jpg
   ├── frame_002.jpg
   ├── frame_003.jpg
   └── frame_004.jpg
   ```

2. Run the script:
   ```bash
   python overlay_images.py
   ```

3. Output image is saved as `output.png`
