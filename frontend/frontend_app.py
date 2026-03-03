import streamlit as st
import requests
import time
from datetime import datetime

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="MealGenius – AI Cart Intelligence",
    page_icon="🧠",
    layout="wide"
)

# ---------------- DARK PREMIUM STYLE ----------------
st.markdown("""
<style>
html, body, [class*="css"]  {
    background-color: #0e1117;
    color: white;
}
.hero-title {
    font-size: 3rem;
    font-weight: 800;
    background: linear-gradient(90deg, #00f5a0, #00d9f5);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero-subtitle {
    font-size: 1.2rem;
    color: #a0a0a0;
}
.card {
    background: #161b22;
    padding: 1rem;
    border-radius: 14px;
    margin-bottom: 1.2rem;
    border: 1px solid #2a2f36;
    transition: 0.3s ease;
}
.card:hover {
    border: 1px solid #00f5a0;
    transform: scale(1.01);
}
.metric-box {
    background: #161b22;
    padding: 1rem;
    border-radius: 14px;
    margin-bottom: 1rem;
    border: 1px solid #2a2f36;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HERO SECTION ----------------
st.markdown('<div class="hero-title">MealGenius – AI Cart Intelligence</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-subtitle">Real-time LightGBM Ranking Engine for Smart Cart Optimization</div>', unsafe_allow_html=True)
st.divider()

# ---------------- SIDEBAR CART BUILDER ----------------
st.sidebar.title("🛒 Cart Builder")

available_items = [f"Item_{i}" for i in range(1, 151)]
cart_items = st.sidebar.multiselect("Select Cart Items", available_items)

city = st.sidebar.selectbox(
    "City",
    ["Mumbai", "Delhi", "Bangalore", "Hyderabad"]
)

meal_time = st.sidebar.selectbox(
    "Meal Time",
    ["Breakfast", "Lunch", "Snacks", "Dinner"]
)

cuisine = st.sidebar.selectbox(
    "Cuisine",
    ["North Indian", "South Indian", "Chinese", "Mughlai", "Italian"]
)

optimize = st.sidebar.button("🚀 Optimize My Cart")

# ---------------- MAIN DASHBOARD ----------------
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("🧠 AI Recommendations")

    if optimize:

        if not cart_items:
            st.error("Please select at least one cart item.")
        else:
            cart_ids = [int(item.split("_")[1]) for item in cart_items]

            payload = {
                "cart_items": cart_ids,
                "city": city,
                "meal_time": meal_time,
                "cuisine": cuisine
            }

            try:
                start_time = time.time()

                with st.spinner("Running AI Ranking Engine..."):
                    response = requests.post(
                        "http://127.0.0.1:8000/full_pipeline",
                        json=payload,
                        timeout=15
                    )

                latency = round((time.time() - start_time) * 1000, 2)

                if response.status_code == 200:
                    data = response.json()
                    recommendations = data.get("recommendations", [])

                    st.success(f"⚡ Inference Time: {latency} ms")

                    if not recommendations:
                        st.warning("No recommendations returned.")
                    else:
                        for idx, rec in enumerate(recommendations[:10], start=1):

                            score = float(rec["score"])

                            # 🔥 NEW CONFIDENCE THRESHOLDS FOR SOFTMAX
                            if score >= 0.60:
                                confidence = "🟢 High Confidence"
                            elif score >= 0.40:
                                confidence = "🟡 Medium Confidence"
                            else:
                                confidence = "🔴 Low Confidence"

                            st.markdown('<div class="card">', unsafe_allow_html=True)

                            if idx == 1:
                                st.markdown(f"## 🥇 Rank #{idx} — {rec['item_name']}")
                            else:
                                st.markdown(f"### 🏆 Rank #{idx} — {rec['item_name']}")

                            st.progress(score)
                            st.caption(f"Score: {round(score,4)} | {confidence}")

                            # Explanation
                            explanations = {
                                1: "Strong cuisine alignment with current cart context.",
                                2: "High affinity based on meal-time behavioral patterns.",
                                3: "Optimizes cart diversity while maintaining cuisine coherence.",
                                4: "Balances beverage and main-course pairing strategy.",
                                5: "Improves overall cart value through contextual complementarity."
                            }

                            if idx in explanations:
                                st.markdown(f"_{explanations[idx]}_")

                            st.markdown('</div>', unsafe_allow_html=True)

                else:
                    st.error(f"Backend error: {response.status_code}")

            except requests.exceptions.RequestException:
                st.error("Cannot connect to backend. Make sure FastAPI is running.")

with col2:
    st.subheader("📊 Cart Insights")

    st.markdown('<div class="metric-box">', unsafe_allow_html=True)
    st.metric("Items Selected", len(cart_items))
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="metric-box">', unsafe_allow_html=True)
    st.metric("City", city)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="metric-box">', unsafe_allow_html=True)
    st.metric("Meal Time", meal_time)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="metric-box">', unsafe_allow_html=True)
    st.metric("Cuisine", cuisine)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="metric-box">', unsafe_allow_html=True)
    st.markdown("### ⚙️ Model Engine")
    st.markdown("""
    - LightGBM Ranking Model  
    - Real-time inference  
    - Cart-sensitive feature encoding  
    - Context-aware scoring  
    """)
    st.markdown('</div>', unsafe_allow_html=True)

st.divider()
st.caption(f"MealGenius AI • Live Ranking Engine • {datetime.now().year}")

st.divider()
st.markdown(
    "<center><small>Powered by LightGBM Ranking Engine • Context-Aware • Real-Time Inference</small></center>",
    unsafe_allow_html=True
)