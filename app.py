import streamlit as st
import joblib
import re

# 1. Page Config
st.set_page_config(page_title="FinSight Analytics", page_icon="📊", layout="wide")

# 2. Custom CSS
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #F4F7F6;
        color: #2C3E50;
    }
    .stTextArea textarea {
        background-color: #FFFFFF;
        border-radius: 8px;
        border: 1px solid #D1D5DB;
        padding: 15px;
        font-size: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .stTextArea textarea:focus {
        border-color: #1E3A8A;
        outline: none;
    }
    .stButton>button {
        background-color: #1E3A8A;
        color: #FFFFFF !important;
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: 600;
        font-size: 16px;
        border: none;
        width: 100%;
        box-shadow: 0 4px 6px rgba(30, 58, 138, 0.2);
    }
    .stButton>button:hover {
        background-color: #152C6B;
        color: #FFFFFF !important;
    }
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
    .metric { font-size: 14px; color: #6B7280; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; }
    .word-hit { background:#FEF3C7; color:#92400E; padding:1px 4px; border-radius:4px; font-weight:600; }
</style>
""", unsafe_allow_html=True)

# 3. Header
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

# 5. Hybrid Engine — corrected with Out-of-Domain guard
BEARISH_PATTERNS = [
    r'\b(profit|profits|revenue|revenues|sales|earnings|shares?|stock|stocks|price|prices|market|index)\b.{0,20}\b(fell|fall|falls|dropped?|drops?|slipped|slips?|declined?|declines?|cut|cuts?|plunged?|plunges?|crashed?)\b',
    r'\b(fell|drop|dropped|slip|slipped|decline|declined|plunge|plunged|loss|losses|crash)\b.{0,20}\b(profit|profits|revenue|sales|earnings|shares?|stock|stocks|price|prices|market|index)\b',
    r'\b(loss|losses|losing|bearish|sell-?off|crash|recession|downturn|default|bankruptcy)\b',
]
BULLISH_PATTERNS = [
    r'\b(profit|profits|revenue|revenues|sales|earnings|shares?|stock|stocks|price|prices|market|index)\b.{0,20}\b(rallied?|rally|rallies|gained?|gains?|surged?|surges?|jumped?|jumps?|rose|rise|rises|climbed?|extended|recovered?|recovery)\b',
    r'\b(rally|rallied|gain|gained|surge|surged|jump|jumped|rose|climb|climbed|recovery|recovered)\b.{0,20}\b(profit|profits|revenue|sales|earnings|shares?|stock|stocks|price|prices|market|index)\b',
    r'\b(bullish|record high|all-time high|breakout|uptrend|outperform|beat expectations)\b',
]

FINANCE_WORDS = [
    'stock', 'stocks', 'market', 'markets', 'share', 'shares', 'price', 'prices',
    'profit', 'profits', 'revenue', 'revenues', 'sales', 'earnings', 'billion',
    'million', 'percent', '%', 'investor', 'investors', 'company', 'companies',
    'bank', 'banks', 'economy', 'economic', 'trade', 'fiscal', 'quarter', 'index',
    'kse', 'nvidia', 'oil', 'inflation', 'growth', 'debt', 'bond', 'finance',
    'financial', 'wall street', 'nasdaq', 'dow', 's&p', 'currency', 'rupee', 'dollar'
]

def has_finance_word(sent):
    low = sent.lower()
    return any(re.search(rf'\b{re.escape(w)}\b', low) for w in FINANCE_WORDS)

def _match_patterns(sent, patterns):
    low = sent.lower()
    hits = []
    for p in patterns:
        for m in re.finditer(p, low):
            hits.append(m.group(0))
    return hits

def highlight_phrase(sentence, hits):
    out = sentence
    for h in sorted(set(hits), key=len, reverse=True):
        out = re.sub(re.escape(h), f'<span class="word-hit">{h}</span>', out, flags=re.IGNORECASE)
    return out

def analyze_text(text):
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]
    if not sentences:
        sentences = [text]

    bullish = bearish = neutral = 0
    breakdown = []

    for sent in sentences:
        # Guard: if sentence has zero financial keywords, default to neutral
        if not has_finance_word(sent):
            pred = 'neutral'
            hits = []
        else:
            base_pred = model.predict([sent])[0]
            pred = base_pred
            hits = []

            b_hits = _match_patterns(sent, BEARISH_PATTERNS)
            u_hits = _match_patterns(sent, BULLISH_PATTERNS)

            if b_hits:
                pred = 'negative'
                hits = b_hits
            elif u_hits:
                pred = 'positive'
                hits = u_hits

        if pred == 'positive':
            bullish += 1
        elif pred == 'negative':
            bearish += 1
        else:
            neutral += 1

        breakdown.append({'sentence': sent, 'prediction': pred.capitalize(), 'hits': hits})

    if bullish > bearish and bullish > neutral:
        overall = 'Bullish'
    elif bearish > bullish and bearish > neutral:
        overall = 'Bearish'
    else:
        overall = 'Neutral'

    return overall, bullish, bearish, neutral, breakdown

# 6. Layout (Single page, no tabs)
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("<h3 style='color: #2C3E50; font-size: 20px;'>Text Input</h3>", unsafe_allow_html=True)
    user_input = st.text_area(
        "Input", height=250,
        placeholder="Paste a financial article, headline, or paragraph here...",
        label_visibility="collapsed"
    )
    analyze_btn = st.button("Analyze Sentiment")

with col2:
    st.markdown("<h3 style='color: #2C3E50; font-size: 20px;'>Analysis Results</h3>", unsafe_allow_html=True)
    result_placeholder = st.empty()
    result_placeholder.markdown("""
    <div style="background-color: #FFFFFF; padding: 30px; border-radius: 12px; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.05); border: 1px dashed #D1D5DB;">
        <p style="color: #9CA3AF; font-size: 16px;">Awaiting input...</p>
    </div>
    """, unsafe_allow_html=True)

# 7. Execution
if analyze_btn and user_input.strip():
    with st.spinner("Processing text..."):
        overall, bull, bear, neu, breakdown = analyze_text(user_input)

        if overall == 'Bullish':
            css_class, text_class, icon = 'bullish', 'bullish-text', '📈'
        elif overall == 'Bearish':
            css_class, text_class, icon = 'bearish', 'bearish-text', '📉'
        else:
            css_class, text_class, icon = 'neutral', 'neutral-text', '⚖️'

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
        with st.expander("View Sentence-by-Sentence Breakdown"):
            for item in breakdown:
                color = "#10B981" if item['prediction'] == 'Positive' else "#EF4444" if item['prediction'] == 'Negative' else "#6B7280"
                sent_html = highlight_phrase(item['sentence'], item['hits']) if item['hits'] else item['sentence']
                st.markdown(f"""
                <div style="padding: 10px; border-bottom: 1px solid #E5E7EB;">
                    <span style="font-weight: 600; color: {color};">[{item['prediction']}]</span>
                    <span style="color: #4B5563;">{sent_html}</span>
                </div>
                """, unsafe_allow_html=True)

elif analyze_btn:
    st.warning("Please enter some text to analyze.")