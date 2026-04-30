"""
SriStar Gold Assistant - Database Configuration
"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Numeric, JSON, ForeignKey
from sqlalchemy.sql import func
from datetime import datetime
from typing import AsyncGenerator

from config import settings


# Create async engine
engine = create_async_engine(
    settings.database_url,
    pool_size=settings.database_pool_size,
    max_overflow=settings.database_max_overflow,
    echo=settings.debug,
)

# Create session factory
async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Create declarative base
Base = declarative_base()


# =============================================================================
# Database Models
# =============================================================================

class Product(Base):
    """Product model for gold jewellery items."""
    
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    category = Column(String(50), nullable=False)  # ring, chain, bangle, coin, bridal
    sub_category = Column(String(100))
    purity = Column(String(20))  # 22K, 24K, 18K
    weight_grams = Column(Numeric(10, 2))
    making_charge_per_gram = Column(Numeric(10, 2))
    gold_rate_per_gram = Column(Numeric(10, 2))
    total_price = Column(Numeric(12, 2))
    images = Column(JSON)  # List of image URLs
    description = Column(Text)
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


class Branch(Base):
    """Branch/location model."""
    
    __tablename__ = "branches"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    address = Column(Text)
    city = Column(String(100))
    state = Column(String(100))
    phone = Column(String(20))
    timing = Column(String(100))
    latitude = Column(Numeric(10, 8))
    longitude = Column(Numeric(11, 8))
    is_active = Column(Boolean, default=True)


class Lead(Base):
    """Customer lead model."""
    
    __tablename__ = "leads"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)  # Encrypted
    city = Column(String(100))
    interest = Column(String(100))  # ring, chain, bangle, coin, investment
    budget_range = Column(String(50))
    source = Column(String(50))  # web, whatsapp, mobile
    status = Column(String(20), default="new")  # new, contacted, converted, lost
    lead_score = Column(Numeric(5, 2))
    assigned_to = Column(String(255))
    notes = Column(Text)
    otp_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


class ChatLog(Base):
    """Chat log model for conversation history."""
    
    __tablename__ = "chat_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100))
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True)
    message = Column(Text)
    response = Column(Text)
    intent = Column(String(100))
    language = Column(String(10))
    created_at = Column(DateTime, default=func.now())


class FAQ(Base):
    """FAQ knowledge base model."""
    
    __tablename__ = "faqs"
    
    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    category = Column(String(50))
    keywords = Column(JSON)  # List of keywords
    language = Column(String(10), default="en")
    is_active = Column(Boolean, default=True)


class GoldRate(Base):
    """Gold rate model."""
    
    __tablename__ = "gold_rates"
    
    id = Column(Integer, primary_key=True, index=True)
    purity = Column(String(20), nullable=False)
    rate_per_gram = Column(Numeric(10, 2), nullable=False)
    effective_date = Column(Date, nullable=False)
    created_at = Column(DateTime, default=func.now())


class AdminUser(Base):
    """Admin user model."""
    
    __tablename__ = "admin_users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), default="admin")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())


class SalesAlert(Base):
    """Sales alert model for high-intent leads."""
    
    __tablename__ = "sales_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    alert_type = Column(String(50))
    message = Column(Text)
    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())


# =============================================================================
# Database Functions
# =============================================================================

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Get database session."""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Initialize database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_db():
    """Drop all database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


# =============================================================================
# Seed Data Functions
# =============================================================================

async def seed_products():
    """Seed initial product data."""
    products = [
        # Coins (Investment)
        {"name": "24K Gold Coin - 1g", "category": "coin", "purity": "24K", "weight_grams": 1, "total_price": 7500},
        {"name": "24K Gold Coin - 5g", "category": "coin", "purity": "24K", "weight_grams": 5, "total_price": 37500},
        {"name": "24K Gold Coin - 10g", "category": "coin", "purity": "24K", "weight_grams": 10, "total_price": 75000},
        
        # Chains
        {"name": "22K Gold Chain - 15g", "category": "chain", "purity": "22K", "weight_grams": 15, "total_price": 85000},
        {"name": "22K Gold Chain - 25g", "category": "chain", "purity": "22K", "weight_grams": 25, "total_price": 140000},
        {"name": "22K Gold Chain - 50g", "category": "chain", "purity": "22K", "weight_grams": 50, "total_price": 280000},
        
        # Rings
        {"name": "22K Gold Ring - 3g", "category": "ring", "purity": "22K", "weight_grams": 3, "total_price": 17000},
        {"name": "22K Gold Ring - 5g", "category": "ring", "purity": "22K", "weight_grams": 5, "total_price": 28000},
        {"name": "24K Gold Ring - 4g", "category": "ring", "purity": "24K", "weight_grams": 4, "total_price": 30000},
        
        # Bangles
        {"name": "22K Gold Bangle - 20g", "category": "bangle", "purity": "22K", "weight_grams": 20, "total_price": 112000},
        {"name": "22K Gold Bangle - 40g", "category": "bangle", "purity": "22K", "weight_grams": 40, "total_price": 224000},
        
        # Bridal Sets
        {"name": "22K Bridal Necklace Set", "category": "bridal", "purity": "22K", "weight_grams": 50, "total_price": 350000},
        {"name": "22K Bridal Full Set", "category": "bridal", "purity": "22K", "weight_grams": 100, "total_price": 700000},
    ]
    
    async with async_session_factory() as session:
        for product_data in products:
            product = Product(**product_data)
            session.add(product)
        await session.commit()


async def seed_faqs():
    """Seed initial FAQ data."""
    faqs = [
        # Gold Rates FAQs
        {
            "question": "What is today's gold rate?",
            "answer": "Today's gold rate for 22K is approximately ₹7,200 per gram and for 24K is approximately ₹7,500 per gram. These rates may vary based on market conditions. Please contact our store for the exact current rate.",
            "category": "gold_rates"
        },
        {
            "question": "What is the making charge?",
            "answer": "Making charges vary based on the design complexity. Typically, making charges range from ₹300 to ₹800 per gram depending on the jewellery design. Plain simple designs have lower making charges while intricate bridal designs have higher charges.",
            "category": "making_charges"
        },
        
        # Purity FAQs
        {
            "question": "What is 22K gold?",
            "answer": "22K gold means 22 parts out of 24 parts are pure gold (91.6% pure). It contains 2 parts of other metals like copper or silver for strength and durability. 22K is ideal for jewellery as it's durable yet has high gold content.",
            "category": "purity"
        },
        {
            "question": "What is 24K gold?",
            "answer": "24K gold is 99.9% pure gold - the purest form available. It's very soft and not ideal for daily wear jewellery. 24K is primarily used for investment coins, bars, and ceremonial pieces.",
            "category": "purity"
        },
        {
            "question": "What is hallmarking?",
            "answer": "Hallmarking is an official certification that guarantees the purity of gold jewellery. In India, BIS (Bureau of Indian Standards) hallmark ensures that the jewellery meets the claimed purity level. All our gold jewellery is BIS hallmarked.",
            "category": "hallmark"
        },
        
        # EMI FAQs
        {
            "question": "Do you offer EMI?",
            "answer": "Yes, we offer easy EMI options through our banking partners. You can purchase gold jewellery through 3-12 month EMIs with minimal documentation. Interest rates vary from 0% to 15% depending on the tenure and bank.",
            "category": "emi"
        },
        
        # Exchange/Return FAQs
        {
            "question": "Can I exchange my old gold?",
            "answer": "Yes! We offer gold exchange scheme. You can exchange your old gold jewellery at current market rate minus making charges. We also offer a buyback guarantee on all our products.",
            "category": "exchange"
        },
        {
            "question": "What is your return policy?",
            "answer": "We offer a 7-day return policy for all jewellery items. If you're not satisfied, you can return the product within 7 days for a full refund or exchange. The product must be in original condition with all certifications.",
            "category": "return"
        },
        
        # Delivery FAQs
        {
            "question": "Do you deliver home?",
            "answer": "Yes, we offer free home delivery across India for orders above ₹50,000. For orders below ₹50,000, a nominal delivery charge applies. We also provide secure insurance-covered delivery for all orders.",
            "category": "delivery"
        },
        
        # Branch FAQs
        {
            "question": "Where are your branches?",
            "answer": "We have branches in Bangalore, Mumbai, Delhi, Chennai, Hyderabad, and Pune. Please visit our website or contact us for the nearest branch and its operating hours.",
            "category": "branches"
        },
    ]
    
    async with async_session_factory() as session:
        for faq_data in faqs:
            faq = FAQ(**faq_data)
            session.add(faq)
        await session.commit()


async def seed_branches():
    """Seed initial branch data."""
    branches = [
        {
            "name": "SriStar Gold - Bangalore",
            "address": "MG Road, Bangalore - 560001",
            "city": "Bangalore",
            "state": "Karnataka",
            "phone": "+91 80 1234 5678",
            "timing": "10:00 AM - 8:00 PM",
            "latitude": 12.9716,
            "longitude": 77.5946
        },
        {
            "name": "SriStar Gold - Mumbai",
            "address": "Zaveri Bazar, Mumbai - 400001",
            "city": "Mumbai",
            "state": "Maharashtra",
            "phone": "+91 22 1234 5678",
            "timing": "10:00 AM - 8:00 PM",
            "latitude": 18.9750,
            "longitude": 72.8258
        },
        {
            "name": "SriStar Gold - Chennai",
            "address": "T. Nagar, Chennai - 600017",
            "city": "Chennai",
            "state": "Tamil Nadu",
            "phone": "+91 44 1234 5678",
            "timing": "10:00 AM - 8:00 PM",
            "latitude": 13.0524,
            "longitude": 80.2508
        },
    ]
    
    async with async_session_factory() as session:
        for branch_data in branches:
            branch = Branch(**branch_data)
            session.add(branch)
        await session.commit()


async def seed_gold_rates():
    """Seed initial gold rates."""
    gold_rates = [
        {"purity": "22K", "rate_per_gram": 7200, "effective_date": datetime.now().date()},
        {"purity": "24K", "rate_per_gram": 7500, "effective_date": datetime.now().date()},
        {"purity": "18K", "rate_per_gram": 5625, "effective_date": datetime.now().date()},
    ]
    
    async with async_session_factory() as session:
        for rate_data in gold_rates:
            rate = GoldRate(**rate_data)
            session.add(rate)
        await session.commit()


async def seed_data():
    """Seed all initial data."""
    await seed_products()
    await seed_faqs()
    await seed_branches()
    await seed_gold_rates()
