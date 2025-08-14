#!/usr/bin/env python3
"""
AI Background Remover - API Server
FastAPI server for background removal API
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import tempfile
import os
from pathlib import Path
from PIL import Image, ImageEnhance
import numpy as np
from rembg import remove, new_session
import io
import base64
from typing import Optional
from pydantic import BaseModel
from auth import auth_router, get_current_user

# FastAPI app
app = FastAPI(
    title="AI Background Remover API",
    description="Advanced background removal API with multiple AI models",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)

class ProcessingOptions(BaseModel):
    model: str = "u2net"
    alpha_matting: bool = False
    alpha_matting_foreground_threshold: int = 240
    alpha_matting_background_threshold: int = 10
    alpha_matting_erode_size: int = 10
    enhance_quality: bool = False
    sharpness: float = 1.0
    contrast: float = 1.0

def process_image_api(input_image: Image.Image, options: ProcessingOptions) -> Image.Image:
    """
    Process image with given options
    """
    try:
        # Prepare session parameters
        session_args = {}
        if options.alpha_matting:
            session_args.update({
                'alpha_matting': True,
                'alpha_matting_foreground_threshold': options.alpha_matting_foreground_threshold,
                'alpha_matting_background_threshold': options.alpha_matting_background_threshold,
                'alpha_matting_erode_size': options.alpha_matting_erode_size
            })
        
        # Remove background
        session = new_session(options.model)
        output_image = remove(input_image, session=session, **session_args)
        
        # Post-processing
        if options.enhance_quality:
            # Convert to PIL Image if it's not already
            if isinstance(output_image, np.ndarray):
                output_image = Image.fromarray(output_image)
            
            # Enhance sharpness
            enhancer = ImageEnhance.Sharpness(output_image)
            output_image = enhancer.enhance(options.sharpness)
            
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(output_image)
            output_image = enhancer.enhance(options.contrast)
        
        return output_image
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "AI Background Remover API",
        "version": "1.0.0",
        "endpoints": {
            "/remove-background": "Remove background from uploaded image",
            "/models": "List available AI models",
            "/health": "Health check"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "background-remover-api"}

@app.get("/models")
async def list_models():
    """List available AI models"""
    models = {
        "u2net": {
            "name": "u2net",
            "description": "General purpose - best for most images",
            "speed": "medium",
            "quality": "high"
        },
        "u2netp": {
            "name": "u2netp", 
            "description": "Lightweight version of u2net",
            "speed": "fast",
            "quality": "good"
        },
        "u2net_human_seg": {
            "name": "u2net_human_seg",
            "description": "Optimized for human portraits",
            "speed": "medium",
            "quality": "very high"
        },
        "u2net_cloth_seg": {
            "name": "u2net_cloth_seg",
            "description": "Specialized for clothing items",
            "speed": "medium",
            "quality": "very high"
        },
        "silueta": {
            "name": "silueta",
            "description": "Fast processing with good quality",
            "speed": "very fast",
            "quality": "good"
        },
        "isnet-general-use": {
            "name": "isnet-general-use",
            "description": "High quality general purpose",
            "speed": "slow",
            "quality": "very high"
        },
        "isnet-anime": {
            "name": "isnet-anime",
            "description": "Optimized for anime/cartoon images",
            "speed": "medium",
            "quality": "high"
        }
    }
    return {"models": models}

@app.post("/remove-background")
async def remove_background(
    file: UploadFile = File(...),
    model: str = "u2net",
    alpha_matting: bool = False,
    alpha_matting_foreground_threshold: int = 240,
    alpha_matting_background_threshold: int = 10,
    alpha_matting_erode_size: int = 10,
    enhance_quality: bool = False,
    sharpness: float = 1.0,
    contrast: float = 1.0
):
    """
    Remove background from uploaded image
    
    Parameters:
    - file: Image file to process
    - model: AI model to use (default: u2net)
    - alpha_matting: Enable alpha matting (default: False)
    - alpha_matting_foreground_threshold: Foreground threshold (0-255, default: 240)
    - alpha_matting_background_threshold: Background threshold (0-255, default: 10)
    - alpha_matting_erode_size: Erode size (0-40, default: 10)
    - enhance_quality: Enable quality enhancement (default: False)
    - sharpness: Sharpness factor (0.5-2.0, default: 1.0)
    - contrast: Contrast factor (0.5-2.0, default: 1.0)
    """
    
    # Validate file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Validate model
    valid_models = ["u2net", "u2netp", "u2net_human_seg", "u2net_cloth_seg", 
                   "silueta", "isnet-general-use", "isnet-anime"]
    if model not in valid_models:
        raise HTTPException(status_code=400, detail=f"Invalid model. Must be one of: {valid_models}")
    
    try:
        # Read image
        image_data = await file.read()
        input_image = Image.open(io.BytesIO(image_data))
        
        # Create options object
        options = ProcessingOptions(
            model=model,
            alpha_matting=alpha_matting,
            alpha_matting_foreground_threshold=alpha_matting_foreground_threshold,
            alpha_matting_background_threshold=alpha_matting_background_threshold,
            alpha_matting_erode_size=alpha_matting_erode_size,
            enhance_quality=enhance_quality,
            sharpness=sharpness,
            contrast=contrast
        )
        
        # Process image
        output_image = process_image_api(input_image, options)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_file:
            output_image.save(tmp_file.name, 'PNG')
            tmp_file_path = tmp_file.name
        
        # Return file response
        return FileResponse(
            tmp_file_path,
            media_type='image/png',
            filename=f"removed_bg_{file.filename}"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@app.post("/remove-background-base64")
async def remove_background_base64(
    image_data: str,
    model: str = "u2net",
    alpha_matting: bool = False,
    alpha_matting_foreground_threshold: int = 240,
    alpha_matting_background_threshold: int = 10,
    alpha_matting_erode_size: int = 10,
    enhance_quality: bool = False,
    sharpness: float = 1.0,
    contrast: float = 1.0
):
    """
    Remove background from base64 encoded image
    
    Parameters:
    - image_data: Base64 encoded image string
    - model: AI model to use (default: u2net)
    - alpha_matting: Enable alpha matting (default: False)
    - alpha_matting_foreground_threshold: Foreground threshold (0-255, default: 240)
    - alpha_matting_background_threshold: Background threshold (0-255, default: 10)
    - alpha_matting_erode_size: Erode size (0-40, default: 10)
    - enhance_quality: Enable quality enhancement (default: False)
    - sharpness: Sharpness factor (0.5-2.0, default: 1.0)
    - contrast: Contrast factor (0.5-2.0, default: 1.0)
    """
    
    try:
        # Decode base64 image
        image_bytes = base64.b64decode(image_data)
        input_image = Image.open(io.BytesIO(image_bytes))
        
        # Create options object
        options = ProcessingOptions(
            model=model,
            alpha_matting=alpha_matting,
            alpha_matting_foreground_threshold=alpha_matting_foreground_threshold,
            alpha_matting_background_threshold=alpha_matting_background_threshold,
            alpha_matting_erode_size=alpha_matting_erode_size,
            enhance_quality=enhance_quality,
            sharpness=sharpness,
            contrast=contrast
        )
        
        # Process image
        output_image = process_image_api(input_image, options)
        
        # Convert to base64
        buffer = io.BytesIO()
        output_image.save(buffer, format='PNG')
        output_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        return {
            "success": True,
            "image_base64": output_base64,
            "format": "PNG"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@app.get("/auth/me")
async def get_me(user=Depends(get_current_user)):
    return {"id": user["id"], "username": user["username"], "email": user["email"], "created_at": user["created_at"]}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 