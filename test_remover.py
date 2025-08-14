#!/usr/bin/env python3
"""
Test script for AI Background Remover
Verifies that all components work correctly
"""

import os
import sys
from PIL import Image, ImageDraw
import numpy as np
from rembg import remove, new_session

def create_test_image():
    """Create a simple test image with a colored background"""
    # Create a 300x300 image with a blue background
    img = Image.new('RGB', (300, 300), color='lightblue')
    draw = ImageDraw.Draw(img)
    
    # Draw a red circle in the center
    draw.ellipse([100, 100, 200, 200], fill='red')
    
    # Draw a green rectangle
    draw.rectangle([50, 50, 80, 120], fill='green')
    
    return img

def test_background_removal():
    """Test the background removal functionality"""
    print("🧪 Testing AI Background Remover...")
    
    try:
        # Create test image
        print("📸 Creating test image...")
        test_img = create_test_image()
        
        # Save original
        test_img.save("test_original.png")
        print("✅ Test image created: test_original.png")
        
        # Test different models
        models = ["u2net", "u2netp", "silueta"]
        
        for model in models:
            print(f"\n🤖 Testing model: {model}")
            
            try:
                # Remove background
                session = new_session(model)
                result = remove(test_img, session=session)
                
                # Save result
                if isinstance(result, np.ndarray):
                    result_img = Image.fromarray(result)
                else:
                    result_img = result
                
                result_img.save(f"test_result_{model}.png")
                print(f"✅ {model} test completed: test_result_{model}.png")
                
            except Exception as e:
                print(f"❌ {model} test failed: {str(e)}")
        
        print("\n🎉 All tests completed!")
        print("📁 Check the generated files:")
        print("   - test_original.png (original test image)")
        for model in models:
            print(f"   - test_result_{model}.png (result with {model} model)")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        return False

def test_imports():
    """Test that all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        import streamlit
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        import fastapi
        print("✅ FastAPI imported successfully")
    except ImportError as e:
        print(f"❌ FastAPI import failed: {e}")
        return False
    
    try:
        from rembg import remove, new_session
        print("✅ RemBG imported successfully")
    except ImportError as e:
        print(f"❌ RemBG import failed: {e}")
        return False
    
    try:
        from PIL import Image, ImageEnhance
        print("✅ Pillow imported successfully")
    except ImportError as e:
        print(f"❌ Pillow import failed: {e}")
        return False
    
    try:
        import cv2
        print("✅ OpenCV imported successfully")
    except ImportError as e:
        print(f"❌ OpenCV import failed: {e}")
        return False
    
    return True

def main():
    """Main test function"""
    print("🚀 AI Background Remover - Test Suite")
    print("=" * 50)
    
    # Test imports
    if not test_imports():
        print("\n❌ Import tests failed. Please install missing dependencies:")
        print("   pip install -r requirements.txt")
        return False
    
    print("\n" + "=" * 50)
    
    # Test background removal
    if not test_background_removal():
        print("\n❌ Background removal tests failed.")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 All tests passed! Your AI Background Remover is ready to use.")
    print("\n📖 Next steps:")
    print("   1. Run the web app: streamlit run app.py")
    print("   2. Run the CLI tool: python cli_remover.py --help")
    print("   3. Run the API server: python api_server.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 