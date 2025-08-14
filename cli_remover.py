#!/usr/bin/env python3
"""
AI Background Remover - Command Line Interface
Advanced command-line tool for batch background removal
"""

import argparse
import os
import sys
from pathlib import Path
from PIL import Image, ImageEnhance
import numpy as np
from rembg import remove, new_session
from tqdm import tqdm
import cv2

def process_image(input_path, output_path, model="u2net", 
                 alpha_matting=False, alpha_matting_foreground_threshold=240,
                 alpha_matting_background_threshold=10, alpha_matting_erode_size=10,
                 enhance_quality=False, sharpness=1.0, contrast=1.0):
    """
    Process a single image to remove background
    """
    try:
        # Read image
        input_image = Image.open(input_path)
        
        # Prepare session parameters
        session_args = {}
        if alpha_matting:
            session_args.update({
                'alpha_matting': True,
                'alpha_matting_foreground_threshold': alpha_matting_foreground_threshold,
                'alpha_matting_background_threshold': alpha_matting_background_threshold,
                'alpha_matting_erode_size': alpha_matting_erode_size
            })
        
        # Remove background
        session = new_session(model)
        output_image = remove(input_image, session=session, **session_args)
        
        # Post-processing
        if enhance_quality:
            # Convert to PIL Image if it's not already
            if isinstance(output_image, np.ndarray):
                output_image = Image.fromarray(output_image)
            
            # Enhance sharpness
            enhancer = ImageEnhance.Sharpness(output_image)
            output_image = enhancer.enhance(sharpness)
            
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(output_image)
            output_image = enhancer.enhance(contrast)
        
        # Save output
        output_image.save(output_path, 'PNG')
        return True
        
    except Exception as e:
        print(f"Error processing {input_path}: {str(e)}")
        return False

def process_directory(input_dir, output_dir, model="u2net", 
                    alpha_matting=False, alpha_matting_foreground_threshold=240,
                    alpha_matting_background_threshold=10, alpha_matting_erode_size=10,
                    enhance_quality=False, sharpness=1.0, contrast=1.0):
    """
    Process all images in a directory
    """
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    # Create output directory if it doesn't exist
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Supported image formats
    supported_formats = {'.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tiff'}
    
    # Get all image files
    image_files = [f for f in input_path.iterdir() 
                   if f.is_file() and f.suffix.lower() in supported_formats]
    
    if not image_files:
        print(f"No supported image files found in {input_dir}")
        return
    
    print(f"Found {len(image_files)} images to process")
    print(f"Using model: {model}")
    print(f"Output directory: {output_dir}")
    print("-" * 50)
    
    # Process each image
    successful = 0
    failed = 0
    
    for image_file in tqdm(image_files, desc="Processing images"):
        output_file = output_path / f"removed_bg_{image_file.name}"
        
        if process_image(
            image_file, output_file, model, alpha_matting,
            alpha_matting_foreground_threshold, alpha_matting_background_threshold,
            alpha_matting_erode_size, enhance_quality, sharpness, contrast
        ):
            successful += 1
        else:
            failed += 1
    
    print("-" * 50)
    print(f"Processing complete!")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Results saved in: {output_dir}")

def main():
    parser = argparse.ArgumentParser(
        description="AI Background Remover - Command Line Interface",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process a single image
  python cli_remover.py input.jpg output.png
  
  # Process all images in a directory
  python cli_remover.py --input-dir ./images --output-dir ./results
  
  # Use specific model with advanced options
  python cli_remover.py input.jpg output.png --model u2net_human_seg --alpha-matting --enhance-quality
  
  # Batch process with custom settings
  python cli_remover.py --input-dir ./photos --output-dir ./processed --model isnet-general-use --sharpness 1.2 --contrast 1.1
        """
    )
    
    # Input/Output arguments
    parser.add_argument('input', nargs='?', help='Input image file')
    parser.add_argument('output', nargs='?', help='Output image file')
    parser.add_argument('--input-dir', help='Input directory for batch processing')
    parser.add_argument('--output-dir', help='Output directory for batch processing')
    
    # Model selection
    parser.add_argument('--model', default='u2net', 
                       choices=['u2net', 'u2netp', 'u2net_human_seg', 'u2net_cloth_seg', 
                               'silueta', 'isnet-general-use', 'isnet-anime'],
                       help='AI model to use for background removal')
    
    # Alpha matting options
    parser.add_argument('--alpha-matting', action='store_true',
                       help='Enable alpha matting for better edge quality')
    parser.add_argument('--alpha-matting-foreground-threshold', type=int, default=240,
                       help='Foreground threshold for alpha matting (0-255)')
    parser.add_argument('--alpha-matting-background-threshold', type=int, default=10,
                       help='Background threshold for alpha matting (0-255)')
    parser.add_argument('--alpha-matting-erode-size', type=int, default=10,
                       help='Erode size for alpha matting (0-40)')
    
    # Post-processing options
    parser.add_argument('--enhance-quality', action='store_true',
                       help='Enable image quality enhancement')
    parser.add_argument('--sharpness', type=float, default=1.0,
                       help='Sharpness enhancement factor (0.5-2.0)')
    parser.add_argument('--contrast', type=float, default=1.0,
                       help='Contrast enhancement factor (0.5-2.0)')
    
    # Information
    parser.add_argument('--list-models', action='store_true',
                       help='List available AI models and their descriptions')
    
    args = parser.parse_args()
    
    # Show model information
    if args.list_models:
        models_info = {
            "u2net": "General purpose - best for most images",
            "u2netp": "Lightweight version of u2net",
            "u2net_human_seg": "Optimized for human portraits",
            "u2net_cloth_seg": "Specialized for clothing items",
            "silueta": "Fast processing with good quality",
            "isnet-general-use": "High quality general purpose",
            "isnet-anime": "Optimized for anime/cartoon images"
        }
        
        print("Available AI Models:")
        print("-" * 50)
        for model, description in models_info.items():
            print(f"{model:20} - {description}")
        return
    
    # Validate arguments
    if args.input_dir and args.output_dir:
        # Batch processing mode
        if not os.path.isdir(args.input_dir):
            print(f"Error: Input directory '{args.input_dir}' does not exist")
            sys.exit(1)
        
        process_directory(
            args.input_dir, args.output_dir, args.model,
            args.alpha_matting, args.alpha_matting_foreground_threshold,
            args.alpha_matting_background_threshold, args.alpha_matting_erode_size,
            args.enhance_quality, args.sharpness, args.contrast
        )
        
    elif args.input and args.output:
        # Single file processing mode
        if not os.path.isfile(args.input):
            print(f"Error: Input file '{args.input}' does not exist")
            sys.exit(1)
        
        # Create output directory if needed
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        success = process_image(
            args.input, args.output, args.model,
            args.alpha_matting, args.alpha_matting_foreground_threshold,
            args.alpha_matting_background_threshold, args.alpha_matting_erode_size,
            args.enhance_quality, args.sharpness, args.contrast
        )
        
        if success:
            print(f"✅ Successfully processed {args.input} -> {args.output}")
        else:
            print(f"❌ Failed to process {args.input}")
            sys.exit(1)
            
    else:
        print("Error: Please provide either input/output files or input/output directories")
        print("Use --help for usage information")
        sys.exit(1)

if __name__ == "__main__":
    main() 