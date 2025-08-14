import streamlit as st
import os
import tempfile
from PIL import Image, ImageEnhance
import numpy as np
import cv2
from rembg import remove, new_session
import io
import base64
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="AI Background Remover Pro",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for beautiful UI
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
    }
    .feature-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 1rem 0;
    }
    .upload-area {
        border: 2px dashed #667eea;
        border-radius: 10px;
        padding: 2rem;
        text-align: center;
        background: #f8f9fa;
    }
    .download-btn {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 5px;
        text-decoration: none;
        display: inline-block;
        margin: 0.5rem;
    }
    .model-info {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .upload-area, .status-area {
        min-height: 220px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">🎨 AI Background Remover Pro</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">The World\'s Most Advanced Open-Source Background Removal Tool</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Model selection
        st.subheader("AI Model")
        model = st.selectbox(
            "Choose AI Model",
            ["u2net", "u2netp", "u2net_human_seg", "u2net_cloth_seg", "silueta", "isnet-general-use", "isnet-anime"],
            help="Different models for different use cases"
        )
        
        # Post-processing options
        st.subheader("🎛️ Post-Processing")
        enhance_quality = st.checkbox("Enhance Image Quality", value=True)
        if enhance_quality:
            sharpness = st.slider("Sharpness", 0.5, 2.0, 1.0, 0.1)
            contrast = st.slider("Contrast", 0.5, 2.0, 1.0, 0.1)
        
        # Advanced options
        st.subheader("🔧 Advanced Options")
        alpha_matting = st.checkbox("Alpha Matting", value=False)
        if alpha_matting:
            alpha_matting_foreground_threshold = st.slider("Foreground Threshold", 0, 255, 240)
            alpha_matting_background_threshold = st.slider("Background Threshold", 0, 255, 10)
            alpha_matting_erode_size = st.slider("Erode Size", 0, 40, 10)
        
        # Batch processing
        st.subheader("📁 Batch Processing")
        batch_mode = st.checkbox("Enable Batch Processing")
        
        # Model information
        st.markdown('<div class="model-info">', unsafe_allow_html=True)
        st.subheader("ℹ️ Model Information")
        model_info = {
            "u2net": "General purpose - best for most images",
            "u2netp": "Lightweight version of u2net",
            "u2net_human_seg": "Optimized for human portraits",
            "u2net_cloth_seg": "Specialized for clothing items",
            "silueta": "Fast processing with good quality",
            "isnet-general-use": "High quality general purpose",
            "isnet-anime": "Optimized for anime/cartoon images"
        }
        st.info(model_info.get(model, "General purpose model"))
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown(
            """
            <style>
            .upload-box {
                border: 2px dashed #667eea;
                border-radius: 10px;
                padding: 2rem;
                background: #f8f9fa;
                min-height: 180px;
                text-align: center;
                margin-bottom: 1rem;
            }
            </style>
            <div class="upload-box">
                <h3 style="margin-top:0;">�� Upload Image</h3>
                <p>Choose an image</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        if batch_mode:
            uploaded_files = st.file_uploader(
                "Drag and drop file here",
                type=['png', 'jpg', 'jpeg', 'webp'],
                accept_multiple_files=True,
                help="Select multiple images for batch processing"
            )
        else:
            uploaded_file = st.file_uploader(
                "Drag and drop file here",
                type=['png', 'jpg', 'jpeg', 'webp'],
                help="Upload an image to remove its background"
            )
            uploaded_files = [uploaded_file] if uploaded_file else []
    
    with col2:
        st.markdown('<div class="status-area">', unsafe_allow_html=True)
        st.subheader("📊 Processing Status")
        
        if uploaded_files:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            processed_images = []
            
            for idx, uploaded_file in enumerate(uploaded_files):
                if uploaded_file is not None:
                    status_text.text(f"Processing {uploaded_file.name}...")
                    
                    # Read image
                    input_image = Image.open(uploaded_file)
                    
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
                    
                    processed_images.append({
                        'name': uploaded_file.name,
                        'image': output_image,
                        'original': input_image
                    })
                    
                    progress_bar.progress((idx + 1) / len(uploaded_files))
            
            status_text.text("✅ Processing complete!")
            progress_bar.empty()
            
            # Display results
            st.subheader("🎯 Results")
            
            for idx, result in enumerate(processed_images):
                col_a, col_b = st.columns(2)
                
                with col_a:
                    st.image(result['original'], caption=f"Original: {result['name']}", use_container_width=True)
                
                with col_b:
                    st.image(result['image'], caption=f"Processed: {result['name']}", use_container_width=True)
                    
                    # Download button
                    buf = io.BytesIO()
                    result['image'].save(buf, format='PNG')
                    buf.seek(0)
                    
                    st.download_button(
                        label=f"📥 Download {result['name']}",
                        data=buf.getvalue(),
                        file_name=f"removed_bg_{result['name']}",
                        mime="image/png"
                    )
            
            # Batch download
            if len(processed_images) > 1:
                st.subheader("📦 Batch Download")
                
                # Create zip file for batch download
                import zipfile
                zip_buffer = io.BytesIO()
                
                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                    for result in processed_images:
                        buf = io.BytesIO()
                        result['image'].save(buf, format='PNG')
                        buf.seek(0)
                        zip_file.writestr(f"removed_bg_{result['name']}", buf.getvalue())
                
                zip_buffer.seek(0)
                
                st.download_button(
                    label="📦 Download All Images (ZIP)",
                    data=zip_buffer.getvalue(),
                    file_name=f"background_removed_images_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip",
                    mime="application/zip"
                )
        else:
            st.info("👆 Please upload an image to get started!")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Features section
    st.markdown("---")
    st.markdown('<h2 style="text-align: center;">✨ Features</h2>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown('<div class="feature-box">', unsafe_allow_html=True)
        st.markdown("**🤖 Multiple AI Models**")
        st.markdown("Choose from 7 different AI models optimized for different use cases")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="feature-box">', unsafe_allow_html=True)
        st.markdown("**⚡ Batch Processing**")
        st.markdown("Process multiple images at once with progress tracking")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="feature-box">', unsafe_allow_html=True)
        st.markdown("**🎛️ Advanced Controls**")
        st.markdown("Fine-tune results with alpha matting and image enhancement")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 2rem;">
        <p>Built with ❤️ </p>
        <p><strong>RemBG</strong> • <strong>Streamlit</strong> • <strong>Pillow</strong> • <strong>OpenCV</strong></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main() 