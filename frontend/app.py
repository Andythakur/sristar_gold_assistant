"""
SriStar Gold Assistant - Streamlit Frontend
A luxurious AI Customer Assistant for Gold Jewellery Retail
"""

import streamlit as st
import requests
import pandas as pd
from datetime import datetime
from typing import Optional, Dict, Any
import uuid

# =============================================================================
# Configuration & Theme
# =============================================================================

# Page Configuration
st.set_page_config(
    page_title="SriStar Gold Assistant",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Luxury Jewellery Theme Colors
THEME = {
    "primary": "#B8860B",          # Dark Golden
    "secondary": "#FFD700",       # Gold
    "background": "#0D0D0D",       # Rich Black
    "surface": "#1A1A1A",        # Dark Gray
    "text": "#FFFFFF",            # White
    "accent": "#C9A227",        # Metallic Gold
    "success": "#4CAF50",         # Green
    "error": "#F44336",           # Red
    "info": "#2196F3",           # Blue
}

# CSS Styles
st.markdown("""
<style>
    /* Main Background */
    .stApp {
        background-color: #0D0D0D;
    }
    
    /* Text Colors */
    h1, h2, h3, h4, h5, h6, p, div {
        color: #FFFFFF !important;
    }
    
    /* Custom Header */
    .luxury-header {
        background: linear-gradient(135deg, #B8860B 0%, #FFD700 50%, #B8860B 100%);
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 20px;
    }
    
    /* Chat Message Styles */
    .chat-message-user {
        background-color: #1A1A1A;
        padding: 15px;
        border-radius: 10px;
        border-left: 4px solid #FFD700;
        margin: 10px 0;
    }
    
    .chat-message-assistant {
        background-color: #1A1A1A;
        padding: 15px;
        border-radius: 10px;
        border-left: 4px solid #B8860B;
        margin: 10px 0;
    }
    
    /* Product Card */
    .product-card {
        background-color: #1A1A1A;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #B8860B;
        margin: 10px 0;
    }
    
    /* Input Fields */
    .stTextInput > div > div {
        background-color: #1A1A1A;
        color: #FFFFFF;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #B8860B 0%, #FFD700 100%);
        color: #0D0D0D;
        border: none;
        font-weight: bold;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #1A1A1A;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #FFD700 !important;
    }
</style>
""", unsafe_allow_html=True)


# =============================================================================
# API Configuration
# =============================================================================

# API Base URL (change for production)
API_BASE_URL = "http://localhost:8000"


def get_api_url(endpoint: str) -> str:
    """Get full API URL."""
    return f"{API_BASE_URL}{endpoint}"


# =============================================================================
# Session State
# =============================================================================

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "language" not in st.session_state:
    st.session_state.language = "en"

if "lead_captured" not in st.session_state:
    st.session_state.lead_captured = False


# =============================================================================
# Helper Functions
# =============================================================================

def get_fallback_response(message: str) -> str:
    """Get fallback responses when API is unavailable."""
    message_lower = message.lower()
    
    if "gold rate" in message_lower or "price of gold" in message_lower:
        return "Today's gold rate for 22K is approximately ₹7,200 per gram and for 24K is approximately ₹7,500 per gram. Rates may vary based on market conditions. Would you like more details?"
    
    if "emi" in message_lower or "installment" in message_lower:
        return "Yes, we offer easy EMI options through our banking partners! You can purchase gold jewellery through 3-12 month EMIs with minimal documentation. Interest rates vary from 0% to 15%."
    
    if "exchange" in message_lower or "sell old gold" in message_lower:
        return "We offer gold exchange scheme. You can exchange your old gold jewellery at current market rate minus making charges. We also offer buyback guarantee on all our products."
    
    if "hallmark" in message_lower:
        return "All our jewellery is BIS hallmarked. Hallmarking is an official certification that guarantees the purity of gold. It includes purity mark, BIS mark, and jeweller's mark."
    
    if "22k" in message_lower or "24k" in message_lower:
        return "22K gold is 91.6% pure (ideal for daily wear). 24K gold is 99.9% pure (used for investment coins). We also offer 18K gold (75% pure) for fashion jewellery."
    
    if "return" in message_lower or "refund" in message_lower:
        return "We offer a 7-day return policy. If you're not satisfied, you can return the product within 7 days for a full refund or exchange."
    
    if "delivery" in message_lower or "shipping" in message_lower:
        return "We offer free home delivery across India for orders above ₹50,000. For orders below, a nominal delivery charge applies. All deliveries are insurance-covered."
    
    if "branch" in message_lower or "store" in message_lower or "location" in message_lower:
        return "We have branches in Bangalore, Mumbai, Chennai, Delhi, Hyderabad, and Pune. Our stores are open from 10 AM to 8 PM daily. Which city would you like to visit?"
    
    if "making charge" in message_lower:
        return "Making charges vary from ₹300 to ₹800 per gram depending on design complexity. Plain designs have lower charges while intricate bridal designs have higher charges."
    
    if "best ring" in message_lower or "ring under" in message_lower or "recommend" in message_lower:
        return "For rings under ₹30,000, I recommend our 22K Gold Ring - 5g (₹28,000) or 22K Gold Ring - 3g (₹17,000). Would you like to see more options?"
    
    if "hello" in message_lower or "hi" in message_lower or "namaste" in message_lower:
        return "Namaste! Welcome to SriStar Gold Company! How can I assist you today? I can help with gold rates, EMI options, product recommendations, and more."
    
    return "Thank you for contacting SriStar Gold Company! I can help you with gold rates, EMI options, product recommendations, exchange policy, and branch locations. What would you like to know?"


def send_chat_message(message: str, language: str = "en") -> Dict[str, Any]:
    """Send message to chat API."""
    try:
        response = requests.post(
            get_api_url("/api/chat/message"),
            json={
                "message": message,
                "session_id": st.session_state.session_id,
                "language": language
            },
            timeout=5
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        # Fallback to local responses when API is unavailable
        return {"response": get_fallback_response(message)}


def get_products_recommendations(budget: float, category: Optional[str] = None) -> list:
    """Get product recommendations."""
    try:
        response = requests.get(
            get_api_url("/api/products/recommend"),
            params={
                "budget": budget,
                "category": category
            },
            timeout=30
        )
        response.raise_for_status()
        return response.json().get("recommendations", [])
    except Exception as e:
        return []


def get_current_gold_rates() -> list:
    """Get current gold rates."""
    try:
        response = requests.get(
            get_api_url("/api/gold-rates/current"),
            timeout=5
        )
        response.raise_for_status()
        return response.json().get("rates", [])
    except Exception as e:
        # Fallback demo data
        return [
            {"purity": "22K", "rate_per_gram": 7200, "effective_date": "2024-01-01"},
            {"purity": "24K", "rate_per_gram": 7500, "effective_date": "2024-01-01"},
            {"purity": "18K", "rate_per_gram": 5625, "effective_date": "2024-01-01"}
        ]


def get_branches(city: Optional[str] = None) -> list:
    """Get branch list."""
    try:
        params = {"city": city} if city else {}
        response = requests.get(
            get_api_url("/api/branches"),
            params=params,
            timeout=5
        )
        response.raise_for_status()
        return response.json().get("branches", [])
    except Exception as e:
        # Fallback demo data
        branches = [
            {"name": "SriStar Gold - Bangalore", "address": "MG Road, Bangalore - 560001", "city": "Bangalore", "phone": "+91 80 1234 5678", "timing": "10:00 AM - 8:00 PM"},
            {"name": "SriStar Gold - Mumbai", "address": "Zaveri Bazar, Mumbai - 400001", "city": "Mumbai", "phone": "+91 22 1234 5678", "timing": "10:00 AM - 8:00 PM"},
            {"name": "SriStar Gold - Chennai", "address": "T. Nagar, Chennai - 600017", "city": "Chennai", "phone": "+91 44 1234 5678", "timing": "10:00 AM - 8:00 PM"},
        ]
        if city:
            return [b for b in branches if b["city"].lower() == city.lower()]
        return branches


def create_lead(name: str, phone: str, city: str, interest: str, budget: str) -> bool:
    """Create a new lead."""
    try:
        response = requests.post(
            get_api_url("/api/leads/capture"),
            json={
                "name": name,
                "phone": phone,
                "city": city,
                "interest": interest,
                "budget_range": budget,
                "source": "web"
            },
            timeout=30
        )
        response.raise_for_status()
        return True
    except Exception as e:
        st.error(f"Error creating lead: {e}")
        return False


# =============================================================================
# UI Components
# =============================================================================

def display_header():
    """Display the luxury header."""
    st.markdown("""
    <div class="luxury-header">
        <h1>🏆 SriStar Gold Assistant</h1>
        <p>Your Trusted Guide to Fine Gold Jewellery</p>
    </div>
    """, unsafe_allow_html=True)


def display_chat_message(message: str, is_user: bool = True):
    """Display a chat message."""
    if is_user:
        st.markdown(f"""
        <div class="chat-message-user">
            <p><strong>You:</strong> {message}</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="chat-message-assistant">
            <p><strong>🏆 Assistant:</strong> {message}</p>
        </div>
        """, unsafe_allow_html=True)


def display_product_card(product: Dict[str, Any]):
    """Display a product card."""
    st.markdown(f"""
    <div class="product-card">
        <h3>{product.get('name', 'Product')}</h3>
        <p><strong>Category:</strong> {product.get('category', 'N/A')}</p>
        <p><strong>Purity:</strong> {product.get('purity', 'N/A')}</p>
        <p><strong>Weight:</strong> {product.get('weight_grams', 'N/A')}g</p>
        <p><strong>Price:</strong> ₹{product.get('total_price', 0):,.0f}</p>
    </div>
    """, unsafe_allow_html=True)


def display_gold_rates():
    """Display current gold rates."""
    rates = get_current_gold_rates()
    
    if rates:
        st.subheader("📊 Today's Gold Rates")
        
        cols = st.columns(len(rates))
        for i, rate in enumerate(rates):
            with cols[i]:
                st.metric(
                    label=rate.get("purity", "N/A"),
                    value=f"₹{rate.get('rate_per_gram', 0):,.0f}/g"
                )
    else:
        st.info("Gold rates unavailable at the moment")


def display_lead_form():
    """Display lead capture form."""
    st.subheader("📝 Get a Call Back")
    
    with st.form("lead_form"):
        name = st.text_input("Name", placeholder="Your Name")
        phone = st.text_input("Phone Number", placeholder="+91 98765 43210")
        city = st.text_input("City", placeholder="Bangalore")
        interest = st.selectbox(
            "Interested In",
            ["Ring", "Chain", "Bangle", "Coin", "Bridal Set", "Investment"]
        )
        budget = st.select_slider(
            "Budget Range",
            options=[
                "Under ₹20,000",
                "₹20,000 - ₹50,000",
                "₹50,000 - ₹1 Lakh",
                "₹1 Lakh - ₹5 Lakh",
                "Above ₹5 Lakh"
            ]
        )
        
        submit = st.form_submit_button("Request Callback")
        
        if submit:
            if name and phone and city:
                success = create_lead(name, phone, city, interest, budget)
                if success:
                    st.success("Thank you! Our team will call you shortly.")
                    st.session_state.lead_captured = True
                else:
                    st.error("Something went wrong. Please try again.")
            else:
                st.warning("Please fill in all required fields.")


def display_product_recommender():
    """Display product recommender."""
    st.subdirectory("💎 Find Your Perfect jewellery")
    
    budget = st.slider(
        "Your Budget (₹)",
        min_value=5000,
        max_value=1000000,
        step=5000,
        value=50000
    )
    
    category = st.selectbox(
        "Category",
        ["Any", "Ring", "Chain", "Bangle", "Coin", "Bridal"]
    )
    
    if st.button("Get Recommendations"):
        cat = None if category == "Any" else category
        products = get_products_recommendations(budget, cat)
        
        if products:
            st.success(f"Found {len(products)} products in your budget!")
            for product in products:
                display_product_card(product)
        else:
            st.info("No products found. Try adjusting your budget.")


def display_branch_locator():
    """Display branch locator."""
    st.subheader("📍 Our Branches")
    
    branches = get_branches()
    
    if branches:
        for branch in branches:
            with st.expander(f"📍 {branch.get('name', 'Branch')}"):
                st.write(f"**Address:** {branch.get('address', 'N/A')}")
                st.write(f"**City:** {branch.get('city', 'N/A')}")
                st.write(f"**Phone:** {branch.get('phone', 'N/A')}")
                st.write(f"**Timing:** {branch.get('timing', 'N/A')}")
    else:
        st.info("Branch information unavailable")


# =============================================================================
# Main Pages
# =============================================================================

def main_chat_page():
    """Main chat interface."""
    display_header()
    
    # Chat container
    chat_container = st.container()
    
    with chat_container:
        # Display existing chat history
        for msg in st.session_state.chat_history:
            display_chat_message(msg["message"], is_user=True)
            display_chat_message(msg["response"], is_user=False)
    
    # Chat input
    col1, col2, col3 = st.columns([6, 1, 1])
    
    with col1:
        user_message = st.text_input(
            "Ask about gold rates, EMI, products...",
            placeholder="Type your message here...",
            key="chat_input"
        )
    
    with col2:
        language = st.selectbox(
            "Language",
            ["English", "Hindi", "Kannada"],
            index=0,
            key="lang_select"
        )
    
    with col3:
        send_button = st.button("Send ➤")
    
    if send_button and user_message:
        # Send message
        lang_code = {"English": "en", "Hindi": "hi", "Kannada": "kn"}.get(language, "en")
        
        response = send_chat_message(user_message, lang_code)
        
        # Update history
        st.session_state.chat_history.append({
            "message": user_message,
            "response": response.get("response", "Something went wrong.")
        })
        
        # Rerun to display new message
        st.rerun()
    
    # Quick actions
    st.markdown("---")
    st.subheader("Quick Questions")
    
    quick_actions = [
        "What is today's gold rate?",
        "Do you offer EMI?",
        "Best ring under ₹30,000",
        "Nearest branch in Bangalore",
        "Exchange old gold?"
    ]
    
    cols = st.columns(5)
    for i, action in enumerate(quick_actions):
        with cols[i]:
            if st.button(action):
                response = send_chat_message(action)
                st.session_state.chat_history.append({
                    "message": action,
                    "response": response.get("response", "Something went wrong.")
                })
                st.rerun()


def main_products_page():
    """Products page."""
    display_header()
    st.title("💎 Our Collection")
    
    # Gold Rates
    display_gold_rates()
    st.markdown("---")
    
    # Product Recommender
    display_product_recommender()


def main_branches_page():
    """Branches page."""
    display_header()
    st.title("📍 Find Us")
    st.write("Visit our branches across India")
    
    display_branch_locator()


def main_contact_page():
    """Contact page."""
    display_header()
    st.title("📞 Contact Us")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("### Get in Touch")
        st.write("**Phone:** +91 80 1234 5678")
        st.write("**Email:** info@sristargold.com")
        st.write("**WhatsApp:** +91 98765 43210")
        st.write("")
        st.write("### Business Hours")
        st.write("Monday - Saturday: 10:00 AM - 8:00 PM")
        st.write("Sunday: 11:00 AM - 6:00 PM")
    
    with col2:
        display_lead_form()


def main_admin_page():
    """Simple admin dashboard."""
    st.title("📊 Admin Dashboard")
    st.write("(Requires authentication)")
    
    # For demo, show basic stats
    st.info("Connect to backend for full admin features")
    
    st.metric("Total Leads", "0")
    st.metric("Today's Leads", "0")
    st.metric("Sales Alerts", "0")


# =============================================================================
# Sidebar Navigation
# =============================================================================

def sidebar():
    """Sidebar navigation."""
    st.sidebar.title("🏆 Navigation")
    
    pages = {
        "💬 Chat": "chat",
        "💎 Products": "products",
        "📍 Branches": "branches",
        "📞 Contact": "contact",
        "📊 Admin": "admin"
    }
    
    selection = st.sidebar.radio("Go to", list(pages.keys()))
    
    return pages[selection]


# =============================================================================
# Main Application
# =============================================================================

def main():
    """Main application."""
    
    # Get page selection
    page = sidebar()
    
    # Route to page
    if page == "chat":
        main_chat_page()
    elif page == "products":
        main_products_page()
    elif page == "branches":
        main_branches_page()
    elif page == "contact":
        main_contact_page()
    elif page == "admin":
        main_admin_page()


# Runner
if __name__ == "__main__":
    main()
