cat << 'EOF' > README.md
# 🍽️ MealGenius – AI Cart Intelligence  
### Cart Smart Add-On Optimization (CSAO) System  
Built for Zomatothon – Problem Statement 2

---

## 🚀 Project Overview

MealGenius is a production-oriented, context-aware Learning-to-Rank system designed to optimize Cart Smart Add-On (CSAO) recommendations for a food delivery platform.

Unlike traditional popularity-based recommenders, MealGenius:

- Models cart progression dynamically  
- Incorporates city-level and meal-time behavior  
- Detects incomplete meal patterns  
- Uses cross-context interaction features  
- Ensures real-time inference (<100ms)  
- Maintains strict training-serving feature parity  

The system transforms static cuisine-driven add-ons into a fully context-sensitive ranking engine.

---

## 🧠 Core Idea

We formulate CSAO as a ranking problem instead of a simple classification task.

We learn:

P(item_added | cart_state, city, meal_time, cuisine)

Each cart state is treated as a ranking group (cart_id), and candidate items are ranked by predicted add-to-cart probability.

---

## 🏗 System Architecture

Orders → Cart Snapshots → Training Data  
↓  
Feature Engineering (Context + Cross Features)  
↓  
LightGBM Ranking Model  
↓  
FastAPI Inference Engine  
↓  
Sigmoid Scaling (UI only)  
↓  
Streamlit Frontend  

---

## 📦 Project Structure

MealGenius-CSAO/  
│  
├── backend/  
│   └── api.py (FastAPI inference engine)  
│  
├── frontend/  
│   └── frontend_app.py (Streamlit UI)  
│  
├── training/  
│   └── train_lightgbm.py (Model training script)  
│  
├── data/  
│   └── items.csv (Synthetic item universe)  
│  
├── model/  
│   └── model.pkl (Trained LightGBM model)  
│  
├── requirements.txt  
├── .gitignore  
└── README.md  

---

## 📊 Data Pipeline

### Snapshot Generation
- Orders transformed into incremental cart-building states  
- Each cart state assigned unique cart_id  
- Preserves city, meal_time, cuisine, and cart_items  

### Context-Aware Candidate Generation
- Removes already selected items  
- Injects realistic probabilistic bias:
  - Dinner → Dessert boost  
  - Lunch → Drink boost  
  - Snacks → Side boost  
  - City → Preferred cuisine boost  

### Feature Engineering

Candidate Features:
- price  
- popularity  
- margin  
- veg_flag  

Cart Aggregates:
- cart_size  
- total_price  
- number_of_mains  
- number_of_sides  
- number_of_drinks  
- number_of_desserts  
- veg_ratio  

Binary Cart Signals:
- has_main  
- has_side  
- has_drink  
- has_dessert  

Cross-Context Features:
- cuisine_match  
- city_cuisine_match  
- is_dinner_dessert  
- is_lunch_drink  
- is_breakfast_drink  
- contextual_score_boost  
- missing_category_indicator  
- price_ratio  
- popularity_weighted_signal  

Note: cart_id is preserved for ranking grouping but never used as a model feature.

---

## 🤖 Model Architecture

We use LightGBM Ranking because:

- Optimized for tabular feature spaces  
- Extremely low inference latency  
- Handles sparse interaction features efficiently  
- Easily scalable  
- Interpretable via feature importance  

Deep learning models were not chosen due to strict latency constraints (200–300ms SLA) and the structured tabular nature of the data.

---

## 📈 Evaluation

Train/Test Split:
- Stratified  
- cart_id grouping preserved  
- Ranking metrics computed on TEST set only  

Metrics Used:
- AUC  
- Precision@3  
- Recall@3  
- NDCG@3  

The model was compared against a popularity-based baseline and demonstrated improved ranking quality and contextual sensitivity.

---

## ⚡ Inference Engine (FastAPI)

- Loads trained model once at startup  
- Generates contextual candidate pool  
- Reconstructs features identically to training  
- Ensures strict feature order parity  
- Returns top-10 ranked recommendations  
- Achieves sub-100ms inference latency locally  

---

## 🎨 Frontend (Streamlit)

- Premium dark-mode SaaS interface  
- Dynamic cart builder  
- Rank medals (🥇🥈🥉)  
- Confidence scoring (sigmoid-scaled display only)  
- Latency measurement  
- Clean separation from ML logic  

The frontend does NOT load the model or perform ML.  
It only collects inputs, sends API requests, and renders ranked results.

---

## 💰 Business Impact

Offline ranking improvements translate into:

- Increased Attach Rate  
- Higher Average Order Value (AOV)  
- Better Cart-to-Order Ratio  
- Reduced irrelevant recommendation fatigue  

Proposed A/B Testing Framework:

Control:
Popularity-based recommendation rail  

Treatment:
Context-aware ranking engine  

Primary Metrics:
- Attach Rate  
- AOV Lift  
- CSAO Rail Share  

Guardrail Metrics:
- Cart-to-Order Rate  
- Cart Abandonment  
- Latency under 300ms  

---

## 🧪 How To Run

Install dependencies:

pip install -r requirements.txt  

Run backend:

uvicorn backend.api:app --reload  

Backend runs at:
http://127.0.0.1:8000  

Run frontend:

streamlit run frontend/frontend_app.py  

---

## 📂 Dataset

Synthetic dataset used for training:

Dataset Link:  
(https://drive.google.com/drive/folders/1K0x-Squ_VtIiGvpgTaVhVR1pNeMYOvcK?usp=sharing)

---

## 🛠 Tech Stack

- Python  
- LightGBM  
- FastAPI  
- Streamlit  
- Pandas  
- NumPy  

---

## 🔮 Future Improvements

- User-level personalization embeddings  
- LLM-powered semantic dish similarity  
- Online learning for real-time adaptation  
- Multi-objective ranking (margin + relevance)  
- Reinforcement learning for dynamic cart optimization  

---

## 📜 License

Built for educational and hackathon purposes.

---

MealGenius transforms static cuisine-based add-ons into a fully context-aware, ranking-driven, real-time optimization engine.

Built for Zomatothon – Problem Statement 2.
EOF
