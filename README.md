# 🎨 AI Background Remover Pro

**The World's Most Advanced Open-Source Background Removal Tool**

A powerful, feature-rich background removal application built with cutting-edge AI models and open-source libraries. Perfect for photographers, designers, e-commerce professionals, and anyone who needs professional-quality background removal.

## ✨ Features

### 🤖 Multiple AI Models
- **u2net** - General purpose, best for most images
- **u2netp** - Lightweight version for faster processing
- **u2net_human_seg** - Optimized for human portraits
- **u2net_cloth_seg** - Specialized for clothing items
- **silueta** - Fast processing with good quality
- **isnet-general-use** - High quality general purpose
- **isnet-anime** - Optimized for anime/cartoon images

### ⚡ Advanced Processing
- **Batch Processing** - Process multiple images at once
- **Alpha Matting** - Advanced edge refinement for perfect results
- **Quality Enhancement** - Sharpness and contrast adjustment
- **Progress Tracking** - Real-time processing status
- **Multiple Formats** - Support for PNG, JPG, JPEG, WebP, BMP, TIFF

### 🎛️ Professional Controls
- **Fine-tuned Parameters** - Adjust thresholds and processing options
- **Post-processing** - Image enhancement and quality improvement
- **Custom Output** - Flexible naming and organization
- **Error Handling** - Robust processing with detailed error reporting

## 🚀 Quick Start

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd BG-Remover
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the web application**
   ```bash
   streamlit run app.py
   ```

4. **Open your browser**
   Navigate to `http://localhost:8501`

## 📖 Usage

### Web Interface

1. **Upload Images**
   - Single image or batch upload
   - Drag and drop support
   - Multiple format support

2. **Configure Settings**
   - Choose AI model based on your needs
   - Enable/disable quality enhancement
   - Adjust alpha matting parameters

3. **Process & Download**
   - Real-time progress tracking
   - Individual or batch download
   - ZIP archive for multiple files

### Command Line Interface

#### Single Image Processing
```bash
python cli_remover.py input.jpg output.png
```

#### Batch Processing
```bash
python cli_remover.py --input-dir ./images --output-dir ./results
```

#### Advanced Options
```bash
python cli_remover.py input.jpg output.png \
  --model u2net_human_seg \
  --alpha-matting \
  --enhance-quality \
  --sharpness 1.2 \
  --contrast 1.1
```

#### List Available Models
```bash
python cli_remover.py --list-models
```

## 🛠️ Advanced Configuration

### Model Selection Guide

| Model | Best For | Speed | Quality |
|-------|----------|-------|---------|
| `u2net` | General purpose | Medium | High |
| `u2netp` | Quick processing | Fast | Good |
| `u2net_human_seg` | Human portraits | Medium | Very High |
| `u2net_cloth_seg` | Clothing items | Medium | Very High |
| `silueta` | Fast processing | Very Fast | Good |
| `isnet-general-use` | High quality | Slow | Very High |
| `isnet-anime` | Anime/cartoons | Medium | High |

### Alpha Matting Parameters

- **Foreground Threshold** (0-255): Controls foreground detection sensitivity
- **Background Threshold** (0-255): Controls background detection sensitivity  
- **Erode Size** (0-40): Controls edge refinement intensity

### Quality Enhancement

- **Sharpness** (0.5-2.0): Enhances image sharpness
- **Contrast** (0.5-2.0): Adjusts image contrast

## 📁 Project Structure

```
BG-Remover/
├── app.py              # Main Streamlit web application
├── cli_remover.py      # Command-line interface
├── requirements.txt     # Python dependencies
├── README.md          # This file
└── examples/          # Example images and results
```

## 🔧 Technical Details

### Dependencies

- **RemBG** - Core background removal engine
- **Streamlit** - Web interface framework
- **Pillow** - Image processing
- **OpenCV** - Computer vision operations
- **NumPy** - Numerical computations

### Supported Formats

**Input**: PNG, JPG, JPEG, WebP, BMP, TIFF
**Output**: PNG (with transparency)

### Performance

- **Single Image**: 2-10 seconds (depending on model and image size)
- **Batch Processing**: Optimized for multiple images
- **Memory Usage**: Efficient processing with minimal RAM usage

## 🎯 Use Cases

### Photography
- Remove backgrounds from product photos
- Create professional portraits
- Prepare images for compositing

### E-commerce
- Product catalog preparation
- Consistent background removal
- Bulk image processing

### Design
- Graphic design projects
- Social media content
- Marketing materials

### Development
- Integration into custom applications
- API development
- Automated workflows

## 🤝 Contributing

We welcome contributions! Please feel free to:

1. **Report Issues** - Bug reports and feature requests
2. **Submit Pull Requests** - Code improvements and new features
3. **Improve Documentation** - Better guides and examples
4. **Share Examples** - Test images and use cases

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **RemBG** - The core background removal library
- **U²-Net** - The underlying AI model architecture
- **Streamlit** - The web framework
- **Open Source Community** - All contributors and maintainers

## 📞 Support

- **Documentation**: Check this README and inline code comments
- **Issues**: Use GitHub issues for bug reports
- **Discussions**: Join our community discussions

---

**Made with ❤️ By Ghulam Nabi by using open-source libraries**

*The most advanced open-source background removal tool in the world* 