# 📊 FinSight Analytics — Financial Sentiment Engine

## Overview
FinSight is a Machine Learning web application that analyzes the sentiment of
financial news, headlines, and full articles. It classifies text as:

- 📈 **Bullish** (positive)
- 📉 **Bearish** (negative)
- ⚖️ **Neutral**

Goal: show how NLP can gauge market tone so analysts can read the mood of
financial news at a glance.

## Methodology
1. **Dataset** — Financial PhraseBank (~4,800 headlines).
2. **Vectorization** — TF-IDF (stop words removed).
3. **Models compared** — Naive Bayes vs Logistic Regression. Logistic
   Regression won on Macro-F1 (0.66 vs 0.62).
4. **Long-text handling** — Regex splits articles into sentences, each
   sentence is scored, then a majority vote gives the overall tone.
5. **Hybrid override** — A small keyword engine corrects known domain-shift
   cases (e.g. "rally", "surge" → Bullish; "slip", "loss", "cut" → Bearish).

## Tech Stack
- Python
- Scikit-Learn (Pipeline, TF-IDF, Logistic Regression)
- Streamlit (custom CSS UI)
- Pandas, NumPy
- Joblib (model serialization)

## Limitations (honest findings)
- **Domain shift** — training data is 2009 European financial news; modern
  terms (Nvidia, crypto, KSE-100) may be misread.
- **Hybrid override** compensates for this.
- **Tone, not truth** — the model predicts sentiment, not actual stock impact.
- **Deep Learning** — LSTM / FinBERT were evaluated but not shipped due to
  environment/network constraints; classical TF-IDF + Logistic Regression
  with a hybrid rule engine was chosen for reliability.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py