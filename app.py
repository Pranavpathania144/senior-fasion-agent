import streamlit as st
import pandas as pd
import plotly.express as px
from crew.fashion_crew import run_fashion_shopping_crew

st.set_page_config(page_title="EasyShop AI — Fashion Helper", page_icon="🛍️", layout="wide")

# Senior-Friendly Accessibility CSS (Large text, high contrast, spacious buttons)
st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        font-size: 19px !important;
    }
    .stButton > button {
        font-size: 22px !important;
        padding: 16px 24px !important;
        border-radius: 12px !important;
        font-weight: bold !important;
    }
    .winner-card {
        background-color: #e8f5e9;
        border: 3px solid #2e7d32;
        border-radius: 15px;
        padding: 24px;
        margin-bottom: 20px;
        color: #1b5e20;
    }
    .payment-box {
        background-color: #fff8e1;
        border: 2px solid #f9a825;
        border-radius: 12px;
        padding: 20px;
        color: #3e2723;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🛍️ EasyShop AI — Your Personal Fashion Assistant")
st.write("Tell us what you want to buy. We will check **Amazon, Flipkart, Myntra, and Ajio** for you and find the safest, best deal.")

st.divider()

# STEP 1: Simple Input Form
st.header("Step 1: What would you like to buy?")

col1, col2 = st.columns(2)
with col1:
    item = st.text_input("Clothing Item", placeholder="Example: Pure Cotton Kurta for Men, Warm Cardigan")
    size = st.selectbox("Select Size", ["S", "M", "L", "XL", "XXL", "Free Size"], index=2)

with col2:
    max_budget = st.number_input("Maximum Budget (in ₹)", min_value=300, max_value=20000, value=1500, step=100)
    preference = st.selectbox(
        "What matters most to you?",
        ["Soft & Comfortable Fabric", "Lowest Price", "Fastest Delivery", "Easy Return Policy"],
    )

if st.button("🔍 Find the Best Option For Me", type="primary", use_container_width=True):
    if not item.strip():
        st.error("Please type what clothing item you are looking for.")
    else:
        with st.spinner("Checking Amazon, Flipkart, Myntra, and Ajio... Please wait a moment."):
            try:
                report = run_fashion_shopping_crew(item, size, int(max_budget), preference)
                st.session_state["report"] = report
            except Exception as e:
                st.error(f"Something went wrong: {e}")

# STEP 2 & 3: Results, Dashboard, and Payment Assistant
if "report" in st.session_state:
    report = st.session_state["report"]
    st.divider()

    # Best Option Banner
    st.header("Step 2: Our Top Recommendation For You")
    st.markdown(
        f"""
        <div class="winner-card">
            <h2>🏆 Best Choice: {report.best_platform} — ₹{report.best_price_inr}</h2>
            <h3>{report.best_product_name}</h3>
            <p style="font-size: 20px;">{report.why_best_simple_english}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Comparative Dashboard
    st.subheader("📊 Easy Comparison Across All 4 Websites")
    df = pd.DataFrame([opt.model_dump() for opt in report.options])

    # Clean Table
    display_df = df[["platform", "product_name", "price_inr", "rating", "delivery_days", "return_policy", "cod_available"]].copy()
    display_df.columns = ["Website", "Item", "Price (₹)", "Rating (/5)", "Delivery (Days)", "Return Policy", "Cash on Delivery"]
    display_df["Cash on Delivery"] = display_df["Cash on Delivery"].map({True: "✅ Yes", False: "❌ No"})
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # Visual Charts
    c1, c2 = st.columns(2)
    with c1:
        fig_price = px.bar(
            df,
            x="platform",
            y="price_inr",
            color="platform",
            text="price_inr",
            title="Price Comparison (₹)",
            labels={"platform": "Website", "price_inr": "Price (₹)"},
        )
        fig_price.update_traces(texttemplate="₹%{text}", textposition="outside")
        st.plotly_chart(fig_price, use_container_width=True)

    with c2:
        fig_del = px.bar(
            df,
            x="platform",
            y="delivery_days",
            color="platform",
            text="delivery_days",
            title="Delivery Speed (Lower is Faster)",
            labels={"platform": "Website", "delivery_days": "Days"},
        )
        fig_del.update_traces(texttemplate="%{text} days", textposition="outside")
        st.plotly_chart(fig_del, use_container_width=True)

    st.divider()

    # STEP 3: Guided Payment Assistant
    st.header("Step 3: Easy & Safe Payment Assistant")

    pay_method = st.radio(
        "How would you like to pay?",
        ["💵 Cash on Delivery (Safest — Pay when item arrives)", "📱 UPI (Google Pay / PhonePe / Paytm)", "💳 Debit / Credit Card"],
    )

    st.markdown('<div class="payment-box">', unsafe_allow_html=True)
    st.markdown("### Follow these simple steps:")
    for idx, step in enumerate(report.payment_guide_steps, start=1):
        st.markdown(f"**{idx}.** {step}")

    if "Cash on Delivery" in pay_method:
        st.info("💡 Tip: On the checkout page, simply select **Pay on Delivery / Cash on Delivery**. You do not need to enter any bank details.")
    elif "UPI" in pay_method:
        st.info("💡 Tip: Select **UPI**, enter your UPI ID (or scan the QR code), and approve the request inside your PhonePe/Google Pay app.")
    else:
        st.warning("🔒 Safety Reminder: Only enter your card OTP on the official bank page. Never share your OTP with anyone over a phone call.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    st.link_button(
        f"🛒 Open {report.best_platform} & Complete Order (₹{report.best_price_inr})",
        url=report.best_buy_url,
        type="primary",
        use_container_width=True,
    )