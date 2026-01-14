# 🔍 FoodForensics

**AI Refund Fraud Detector for Food Photography**

FoodForensics is a web application that detects AI-generated edits in food photos, specifically targeting fraudulent claims of contamination (like insect insertions) used in refund scams.

## Features

- **📝 Metadata Analysis**: Examines EXIF data for signs of editing software or missing camera information
- **📊 Error Level Analysis (ELA)**: Reveals compression inconsistencies that indicate image manipulation  
- **🎯 Noise Variance Detection**: Identifies unnaturally smooth regions typical of AI inpainting
- **📈 Suspicion Scoring**: Provides a 0-100% risk score with detailed breakdown

## Installation

1. **Clone or download the project**

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Start the application**
   ```bash
   streamlit run app.py
   ```

2. **Open your browser** to `http://localhost:8501`

3. **Upload an image** (JPG, JPEG, or PNG format)

4. **Review the analysis**:
   - Original image alongside ELA heatmap
   - Detailed breakdown of metadata, ELA, and noise analysis
   - Overall suspicion score with risk level

## Understanding the Results

### Suspicion Score Breakdown
- **0-39%** 🟢 Low Risk - Image appears authentic
- **40-69%** 🟡 Medium Risk - Some indicators of manipulation
- **70-100%** 🔴 High Risk - Strong indicators of manipulation

### Score Components
| Analysis | Weight | What it detects |
|----------|--------|-----------------|
| Metadata | 40% | Editing software, missing EXIF data |
| ELA | 40% | Compression inconsistencies from edits |
| Noise | 20% | AI-smoothed regions lacking natural grain |

### ELA Heatmap Interpretation
- **Uniform brightness**: Consistent compression = likely original
- **Bright spots/regions**: Different compression = possibly edited
- **Sharp boundaries**: Clear edges in heatmap = potential cut-paste

## Project Structure

```
foodforensics/
├── app.py           # Streamlit frontend application
├── analyzer.py      # Core analysis modules (metadata, ELA, noise)
├── requirements.txt # Python dependencies
└── README.md        # This file
```

## Technical Details

### Metadata Analysis
Extracts and examines EXIF data looking for:
- Software tags (Adobe, GIMP, Canva, etc.)
- Missing camera information
- Timestamp inconsistencies

### Error Level Analysis (ELA)
1. Re-compresses image at known JPEG quality
2. Calculates pixel-by-pixel difference
3. Amplifies differences to create heatmap
4. Higher variance between regions = higher manipulation probability

### Noise Variance Detection
1. Converts image to grayscale
2. Applies Laplacian filter for edge/noise detection
3. Divides into 4x4 grid and calculates variance per region
4. High variance between regions indicates possible AI inpainting

## Limitations

- No system is 100% accurate - use results as indicators
- Very high compression can create false positives
- Some legitimate edits (cropping, color correction) may trigger warnings
- Always combine with human judgment

## Dependencies

- `streamlit` - Web interface
- `opencv-python-headless` - Image processing
- `pillow` - Image handling and EXIF extraction
- `numpy` - Numerical operations
- `scikit-image` - Advanced image analysis

## License

For educational and investigative purposes.
