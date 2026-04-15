#!/usr/bin/env python3
"""
Overlay multiple images into a single image.

This script reads images from a directory, sorts them by filename,
and overlays them to create a single composite image.
"""

import os
import sys
from pathlib import Path
from PIL import Image
import numpy as np


def get_sorted_images(directory):
    """
    Get sorted list of image files from a directory.
    
    Args:
        directory: Path to directory containing images
        
    Returns:
        List of sorted image file paths
    """
    image_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff'}
    image_files = []
    
    for file in os.listdir(directory):
        if Path(file).suffix.lower() in image_extensions:
            image_files.append(os.path.join(directory, file))
    
    # Sort by filename
    image_files.sort()
    return image_files


def overlay_images(
    image_paths,
    output_path='output.png',
    keep_last_opaque=True,
    motion_threshold=85.0,
    non_last_strength=1.5,
):
    """
    Overlay multiple images into a single image.
    
    Args:
        image_paths: List of paths to images to overlay
        output_path: Path where output image will be saved
        keep_last_opaque: Whether to place last-frame moving pixels on top of base blend
        motion_threshold: RGB distance threshold for motion mask in last frame
        non_last_strength: Amplification factor for non-last-frame trails (>=1.0)
        
    Returns:
        PIL Image object of the result
    """
    if not image_paths:
        print("Error: No images found to overlay")
        return None
    
    print(f"Loading {len(image_paths)} images...")
    images = []
    static_image = None
    
    # Load all images
    for path in image_paths:
        try:
            img = Image.open(path).convert('RGB')
            filename = os.path.basename(path)
            if Path(filename).stem.lower() == 'static':
                static_image = img
                print(f"  Loaded static reference: {os.path.basename(path)} - {img.size}")
            else:
                images.append(img)
                print(f"  Loaded: {os.path.basename(path)} - {img.size}")
        except Exception as e:
            print(f"  Error loading {path}: {e}")
            continue
    
    if not images:
        print("Error: No images could be loaded")
        return None
    
    # Ensure all images have the same size (resize to first image's size)
    target_size = images[0].size
    print(f"\nResizing all images to: {target_size}")
    
    resized_images = []
    for img in images:
        if img.size != target_size:
            img = img.resize(target_size, Image.Resampling.LANCZOS)
        resized_images.append(img)
    
    # Convert to numpy arrays for blending
    arrays = [np.array(img, dtype=np.float32) for img in resized_images]
    
    # Step 1: blend all non-last frames with average mode.
    print("\nBlending non-last frames using 'average' mode...")
    if len(arrays) > 1:
        result_array = np.mean(arrays[:-1], axis=0)
    else:
        result_array = arrays[0].copy()

    # Amplify non-last trails relative to static reference so they appear less transparent.
    if len(arrays) > 1 and non_last_strength > 1.0:
        if static_image is not None:
            if static_image.size != target_size:
                static_image = static_image.resize(target_size, Image.Resampling.LANCZOS)
            static_reference = np.array(static_image, dtype=np.float32)
        else:
            static_reference = np.median(np.stack(arrays[:-1], axis=0), axis=0)
        result_array = static_reference + non_last_strength * (result_array - static_reference)

    # Step 2: lay last-frame moving pixels on top of the average.
    if keep_last_opaque and len(arrays) > 1:
        last_array = arrays[-1]
        if static_image is not None:
            if static_image.size != target_size:
                static_image = static_image.resize(target_size, Image.Resampling.LANCZOS)
            motion_reference = np.array(static_image, dtype=np.float32)
            print("Using 'static.png' as motion reference for last frame.")
        else:
            motion_reference = result_array
        motion_map = np.linalg.norm(last_array - motion_reference, axis=2)
        motion_mask = motion_map > motion_threshold
        result_array[motion_mask] = last_array[motion_mask]

    # Convert back to image
    result_array = np.clip(result_array, 0, 255).astype(np.uint8)
    result_image = Image.fromarray(result_array)
    
    # Save output
    result_image.save(output_path)
    print(f"\nOverlay complete! Saved to: {output_path}")
    print(f"Output image size: {result_image.size}")
    
    return result_image


def main():
    """Main entry point."""
    # Default paths
    input_dir = './data/frames'
    output_file = './output.png'
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        input_dir = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    
    # Validate input directory
    if not os.path.isdir(input_dir):
        print(f"Error: Input directory '{input_dir}' not found")
        print("Usage: python overlay_images.py [input_dir] [output_file]")
        sys.exit(1)
    
    # Get sorted images
    image_paths = get_sorted_images(input_dir)
    
    if not image_paths:
        print(f"Error: No images found in '{input_dir}'")
        sys.exit(1)
    
    print(f"Found {len(image_paths)} images in '{input_dir}'")
    
    # Overlay images
    overlay_images(image_paths, output_path=output_file)


if __name__ == '__main__':
    main()
