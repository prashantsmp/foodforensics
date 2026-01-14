"""
FoodForensics: AI Refund Fraud Detector
A Streamlit web application for detecting AI-generated edits in food photography.
"""

import streamlit as st
from PIL import Image
import numpy as np
from analyzer import (
    analyze_metadata,
    perform_ela,
    detect_noise_variance,
    calculate_suspicion_score
)

# Page configuration
st.set_page_config(
    page_title="FoodForensics",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1E3A5F;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .risk-high {
        color: #DC3545;
        font-weight: bold;
    }
    .risk-medium {
        color: #FFC107;
        font-weight: bold;
    }
    .risk-low {
        color: #28A745;
        font-weight: bold;
    }
    .analysis-section {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
    }
    .stProgress > div > div > div > div {
        background-color: #1E3A5F;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="main-header">🔍 FoodForensics</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">AI Refund Fraud Detector for Food Photography</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("ℹ️ About")
    st.markdown("""
    **FoodForensics** detects AI-generated edits in food photos, 
    specifically targeting fraudulent claims of contamination 
    (like insect insertions) used in refund scams.
    
    ---
    
    **Analysis Methods:**
    
    🔬 **Metadata Analysis**  
    Examines EXIF data for signs of editing software or missing camera information.
    
    📊 **Error Level Analysis (ELA)**  
    Reveals compression inconsistencies that indicate image manipulation.
    
    🎯 **Noise Variance Detection**  
    Identifies unnaturally smooth regions typical of AI inpainting.
    
    ---
    
    **Scoring:**
    - 🟢 0-39%: Low Risk
    - 🟡 40-69%: Medium Risk  
    - 🔴 70-100%: High Risk
    """)
    
    st.markdown("---")
    st.markdown("**Settings**")
    ela_quality = st.slider("ELA Compression Quality", 70, 95, 90, 
                           help="Lower values increase sensitivity but may cause false positives")
    ela_scale = st.slider("ELA Amplification", 10, 40, 20,
                         help="Higher values make differences more visible")

# Main content
uploaded_file = st.file_uploader(
    "Upload an image to analyze",
    type=["jpg", "jpeg", "png"],
    help="Supported formats: JPG, JPEG, PNG"
)

if uploaded_file is not None:
    try:
        # Load the image
        image = Image.open(uploaded_file)
        
        # Display progress
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Step 1: Display images
        status_text.text("Loading image...")
        progress_bar.progress(10)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📸 Original Image")
            st.image(image, use_container_width=True)
        
        # Step 2: Perform ELA
        status_text.text("Performing Error Level Analysis...")
        progress_bar.progress(30)
        
        ela_image, ela_score = perform_ela(image, quality=ela_quality, scale=ela_scale)
        
        with col2:
            st.subheader("🔥 ELA Heatmap")
            st.image(ela_image, use_container_width=True)
            st.caption("Brighter areas indicate potential manipulation")
        
        # Step 3: Analyze metadata
        status_text.text("Analyzing metadata...")
        progress_bar.progress(60)
        
        metadata_result = analyze_metadata(image)
        
        # Step 4: Analyze noise variance
        status_text.text("Analyzing noise patterns...")
        progress_bar.progress(80)
        
        noise_result = detect_noise_variance(image)
        
        # Step 5: Calculate final score
        status_text.text("Calculating suspicion score...")
        progress_bar.progress(90)
        
        suspicion_score, risk_level = calculate_suspicion_score(
            metadata_result, ela_score, noise_result
        )
        
        progress_bar.progress(100)
        status_text.empty()
        progress_bar.empty()
        
        # Results section
        st.markdown("---")
        st.header("📋 Analysis Report")
        
        # Main score display
        score_col1, score_col2, score_col3 = st.columns([1, 2, 1])
        
        with score_col2:
            st.markdown("### Overall Suspicion Score")
            
            # Color based on score
            if suspicion_score >= 70:
                color = "#DC3545"
            elif suspicion_score >= 40:
                color = "#FFC107"
            else:
                color = "#28A745"
            
            st.markdown(f"""
            <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%); border-radius: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                <h1 style="font-size: 4rem; color: {color}; margin: 0;">{suspicion_score}%</h1>
                <p style="font-size: 1.5rem; margin: 0.5rem 0 0 0;">{risk_level}</p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Detailed analysis in columns
        detail_col1, detail_col2, detail_col3 = st.columns(3)
        
        with detail_col1:
            st.subheader("📝 Metadata Analysis")
            
            # Risk badge
            risk_color = {"High": "#DC3545", "Medium": "#FFC107", "Low": "#28A745"}
            badge_color = risk_color.get(metadata_result["risk_level"], "#666")
            st.markdown(f"""
            <span style="background: {badge_color}; color: white; padding: 0.25rem 0.75rem; border-radius: 15px; font-size: 0.9rem;">
                {metadata_result["risk_level"]} Risk
            </span>
            """, unsafe_allow_html=True)
            
            st.markdown("")
            
            # Flags
            for flag in metadata_result["flags"]:
                st.markdown(flag)
            
            # Software info
            if metadata_result["software"]:
                st.info(f"**Software detected:** {metadata_result['software']}")
            
            # Expandable EXIF data
            if metadata_result["exif_data"]:
                with st.expander("View full EXIF data"):
                    for key, value in metadata_result["exif_data"].items():
                        if not isinstance(value, bytes):
                            st.text(f"{key}: {value}")
        
        with detail_col2:
            st.subheader("📊 ELA Analysis")
            
            # ELA score indicator
            st.metric(
                label="Anomaly Score",
                value=f"{ela_score:.1f}%",
                delta=None
            )
            
            if ela_score >= 50:
                st.warning("⚠️ High compression inconsistency detected")
                st.markdown("""
                The ELA heatmap shows significant differences in compression 
                levels across the image, which may indicate:
                - Regions that were added or modified
                - Copy-paste operations from different sources
                - AI-generated insertions
                """)
            elif ela_score >= 25:
                st.info("ℹ️ Moderate compression variations detected")
                st.markdown("""
                Some areas show different compression characteristics.
                This could be from:
                - Normal editing (cropping, resizing)
                - Image re-saving
                - Minor touch-ups
                """)
            else:
                st.success("✅ Compression levels appear consistent")
                st.markdown("""
                The image shows uniform compression characteristics,
                suggesting it hasn't been heavily manipulated.
                """)
        
        with detail_col3:
            st.subheader("🎯 Noise Analysis")
            
            # Noise metrics
            st.metric(
                label="Inconsistency Score",
                value=f"{noise_result['inconsistency_score']:.1f}%"
            )
            
            st.metric(
                label="Overall Variance",
                value=f"{noise_result['overall_variance']:.1f}"
            )
            
            # Flags
            for flag in noise_result["flags"]:
                st.markdown(flag)
            
            # Variance range
            with st.expander("Region variance details"):
                st.markdown(f"""
                - **Min variance:** {noise_result['min_variance']:.2f}
                - **Max variance:** {noise_result['max_variance']:.2f}
                - **Ratio:** {(noise_result['min_variance'] / noise_result['max_variance'] * 100):.1f}% 
                  (lower = more suspicious)
                """)
        
        # Interpretation guide
        st.markdown("---")
        st.header("🔎 Interpretation Guide")
        
        interpret_col1, interpret_col2 = st.columns(2)
        
        with interpret_col1:
            st.markdown("""
            **What to look for in the ELA Heatmap:**
            
            - **Uniform brightness**: Original, unedited areas typically show similar brightness levels
            - **Bright spots/regions**: May indicate areas that were added or modified after the original photo
            - **Sharp boundaries**: Distinct edges in the heatmap often reveal where edits were made
            - **Different textures**: AI-generated content often has different compression characteristics
            """)
        
        with interpret_col2:
            st.markdown("""
            **Understanding the scores:**
            
            - **Suspicion Score**: Weighted combination of all analysis methods
            - **Metadata**: Missing or edited software tags increase risk
            - **ELA Score**: Higher values = more compression inconsistency  
            - **Noise Inconsistency**: Detects unnaturally smooth AI-generated regions
            
            *Note: No automated system is 100% accurate. Use these results as indicators, not definitive proof.*
            """)
        
    except Exception as e:
        st.error(f"Error processing image: {str(e)}")
        st.info("Please ensure you've uploaded a valid image file (JPG, JPEG, or PNG)")

else:
    # Placeholder when no image is uploaded
    st.info("👆 Upload an image to begin analysis")
    
    # Demo section
    st.markdown("---")
    st.header("🎓 How It Works")
    
    how_col1, how_col2, how_col3 = st.columns(3)
    
    with how_col1:
        st.markdown("""
        ### 1️⃣ Metadata Analysis
        
        Every photo contains hidden data (EXIF) about how it was created:
        
        - Camera make and model
        - Date and time taken
        - Software used for editing
        
        **Red flags:**
        - Missing metadata (common in AI images)
        - Editing software detected
        - Inconsistent timestamps
        """)
    
    with how_col2:
        st.markdown("""
        ### 2️⃣ Error Level Analysis
        
        When a JPEG is resaved, it accumulates compression errors differently:
        
        - Original areas: Uniform error levels
        - Edited areas: Different error patterns
        
        **The heatmap reveals:**
        - Inserted objects that "glow"
        - Copy-paste operations
        - AI-generated additions
        """)
    
    with how_col3:
        st.markdown("""
        ### 3️⃣ Noise Detection
        
        Real photos have natural grain from camera sensors:
        
        - Consistent noise patterns
        - Texture variations
        
        **AI tells:**
        - Unnaturally smooth regions
        - Inconsistent noise between areas
        - "Perfect" textures
        """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <p>FoodForensics v1.0 | For educational and investigative purposes</p>
    <p style="font-size: 0.8rem;">Results are indicative, not definitive. Always combine with human judgment.</p>
</div>
""", unsafe_allow_html=True)
