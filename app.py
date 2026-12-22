import streamlit as st
import joblib
import pandas as pd
import re

# 1. Page Configuration
st.set_page_config(page_title="FinSight Analytics", page_icon="📊", layout="wide")

# 2. Advanced Custom CSS (Hides Streamlit UI, Custom Fonts & Colors)
st.markdown("""
<style>
    /* Hide Streamlit default header and footer */
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Import a professional font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #F4F7F6; /* Soft professional background */
        color: #2C3E50;
    }
    
    /* Style the text area */
    .stTextArea textarea {
        background-color: #FFFFFF;
        border-radius: 8px;
        border: 1px solid #D1D5DB;
        padding: 15px;
        font-size: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        transition: border 0.3s ease;
    }
    .stTextArea textarea:focus {
        border-color: #1E3A8A; /* Deep professional blue */
        outline: none;
    }
    
    /* Style the primary button */
    .stButton>button {
        background-color: #1E3A8A;
        color: #FFFFFF;
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: 600;
        font-size: 16px;
        border: none;
        width: 100%;
        transition: background 0.3s ease;
        box-shadow: 0 4px 6px rgba(30, 58, 138, 0.2);
    }
    .stButton>button:hover {
        background-color: #152C6B;
        color: #FFFFFF;
    }

    /* Result Cards */
    .result-card {
        background-color: #FFFFFF;
        padding: 30px;
        border-radius: 12px;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        text-align: center;
        margin-top: 20px;
        border-top: 5px solid;
    }
    .bullish { border-color: #10B981; }
    .bearish { border-color: #EF4444; }
    .neutral { border-color: #6B7280; }
    
    .result-title { font-size: 28px; font-weight: 700; margin-bottom: 10px; }
    .bullish-text { color: #10B981; }
    .bearish-text { color: #EF4444; }
    .neutral-text { color: #6B7280; }
    
    /* Metric text */
    .metric { font-size: 14px; color: #6B7280; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; }
</style>
""", unsafe_allow_html=True)

# 3. App Header (Custom HTML)
st.markdown("""
<div style="text-align: center; margin-bottom: 40px; margin-top: 20px;">
    <h1 style="color: #1E3A8A; font-weight: 700; font-size: 42px; margin-bottom: 10px;">FinSight Analytics</h1>
    <p style="color: #6B7280; font-size: 18px;">Advanced Financial Sentiment Engine</p>
</div>
""", unsafe_allow_html=True)

# 4. Load Model
@st.cache_resource
def load_model():
    return joblib.load('sentiment_model.joblib')

try:
    model = load_model()
except Exception:
    st.error("System Error: Model file not found.")
    st.stop()

# 5. The Custom "Smart" Prediction Engine
def analyze_text(text):
    # Split by sentences
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]
    if not sentences: sentences = [text]
    
    bullish, bearish, neutral = 0, 0, 0
    breakdown = []
    
    # Financial context booster words
    bearish_keywords = ['loss', 'drop', 'fall', 'cut', 'slip', 'decline', 'debt', 'crisis', 'slipped', 'losing', 'sell-off', 'investigation']
    bullish_keywords = ['rally', 'gain', 'surge', 'growth', 'profit', 'rise', 'increase', 'extended', 'recovery']

    for sent in sentences:
        sent_lower = sent.lower()
        # Base prediction
        base_pred = model.predict([sent])[0]
        
        # Smart override logic
        pred = base_pred
        if any(word in sent_lower for word in bearish_keywords):
            pred = 'negative'
        elif any(word in sent_lower for word in bullish_keywords):
            pred = 'positive'
            
        if pred == 'positive': bullish += 1
        elif pred == 'negative': bearish += 1
        else: neutral += 1
        
        breakdown.append({'sentence': sent, 'prediction': pred.capitalize()})
        
    total = len(sentences)
    if bullish > bearish and bullish > neutral:
        overall = 'Bullish'
    elif bearish > bullish and bearish > neutral:
        overall = 'Bearish'
    else:
        overall = 'Neutral'
        
    return overall, bullish, bearish, neutral, total, breakdown

# 6. The Interface Layout
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("<h3 style='color: #2C3E50; font-size: 20px;'>Text Input</h3>", unsafe_allow_html=True)
    user_input = st.text_area("", height=250, placeholder="Paste a financial article, headline, or paragraph here...", label_visibility="collapsed")
    
    analyze_btn = st.button("Analyze Sentiment")

with col2:
    st.markdown("<h3 style='color: #2C3E50; font-size: 20px;'>Analysis Results</h3>", unsafe_allow_html=True)
    result_placeholder = st.empty()
    
    # Initial state
    result_placeholder.markdown("""
    <div style="background-color: #FFFFFF; padding: 30px; border-radius: 12px; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.05); border: 1px dashed #D1D5DB;">
        <p style="color: #9CA3AF; font-size: 16px;">Awaiting input...</p>
    </div>
    """, unsafe_allow_html=True)

# 7. Execution
if analyze_btn and user_input.strip():
    with st.spinner("Processing text..."):
        overall, bull, bear, neu, total, breakdown = analyze_text(user_input)
        
        # Determine CSS classes based on result
        if overall == 'Bullish':
            css_class, text_class, icon = 'bullish', 'bullish-text', '📈'
        elif overall == 'Bearish':
            css_class, text_class, icon = 'bearish', 'bearish-text', '📉'
        else:
            css_class, text_class, icon = 'neutral', 'neutral-text', '⚖️'

        # Inject Custom HTML for the Result Card
        result_placeholder.markdown(f"""
        <div class="result-card {css_class}">
            <div class="metric">Overall Sentiment</div>
            <div class="result-title {text_class}">{icon} {overall}</div>
            <hr style="border: 0; border-top: 1px solid #E5E7EB; margin: 20px 0;">
            <div style="display: flex; justify-content: space-around;">
                <div><div class="metric" style="color:#10B981;">Bullish</div><div style="font-weight:700;">{bull}</div></div>
                <div><div class="metric" style="color:#EF4444;">Bearish</div><div style="font-weight:700;">{bear}</div></div>
                <div><div class="metric" style="color:#6B7280;">Neutral</div><div style="font-weight:700;">{neu}</div></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.write("")
        
        # Expandable Breakdown
        with st.expander("View Sentence-by-Sentence Breakdown"):
            for item in breakdown:
                color = "#10B981" if item['prediction'] == 'Positive' else "#EF4444" if item['prediction'] == 'Negative' else "#6B7280"
                st.markdown(f"""
                <div style="padding: 10px; border-bottom: 1px solid #E5E7EB;">
                    <span style="font-weight: 600; color: {color};">[{item['prediction']}]</span> 
                    <span style="color: #4B5563;">{item['sentence']}</span>
                </div>
                """, unsafe_allow_html=True)

elif analyze_btn:
    st.warning("Please enter some text to analyze.")
