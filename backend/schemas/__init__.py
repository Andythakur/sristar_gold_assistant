"""
SriStar Gold Assistant - Pydantic Schemas
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from enum import Enum


# =============================================================================
# Enums
# =============================================================================

class LeadSource(str, Enum):
    """Lead source enumeration."""
    WEB = "web"
    WHATSAPP = "whatsapp"
    MOBILE = "mobile"


class LeadStatus(str, Enum):
    """Lead status enumeration."""
    NEW = "new"
    CONTACTED = "contacted"
    CONVERTED = "converted"
    LOST = "lost"


class ProductCategory(str, Enum):
    """Product category enumeration."""
    RING = "ring"
    CHAIN = "chain"
    BANGLE = "bangle"
    COIN = "coin"
    BRIDAL = "bridal"
    PENDANT = "pendant"
    EARRING = "earring"


class PurityType(str, Enum):
    """Gold purity type enumeration."""
    K18 = "18K"
    K22 = "22K"
    K24 = "24K"


class LanguageType(str, Enum):
    """Language type enumeration."""
    ENGLISH = "en"
    HINDI = "hi"
    KANNADA = "kn"


# =============================================================================
# Product Schemas
# =============================================================================

class ProductBase(BaseModel):
    """Base product schema."""
    name: str = Field(..., description="Product name")
    category: ProductCategory = Field(..., description="Product category")
    sub_category: Optional[str] = Field(None, description="Product sub-category")
    purity: PurityType = Field(..., description="Gold purity")
    weight_grams: float = Field(..., description="Weight in grams")
    making_charge_per_gram: Optional[float] = Field(None, description="Making charge per gram")
    gold_rate_per_gram: Optional[float] = Field(None, description="Gold rate per gram")
    total_price: float = Field(..., description="Total price")
    images: Optional[List[str]] = Field(None, description="List of image URLs")
    description: Optional[str] = Field(None, description="Product description")


class ProductCreate(ProductBase):
    """Schema for creating a product."""
    pass


class ProductUpdate(BaseModel):
    """Schema for updating a product."""
    name: Optional[str] = None
    category: Optional[ProductCategory] = None
    sub_category: Optional[str] = None
    purity: Optional[PurityType] = None
    weight_grams: Optional[float] = None
    making_charge_per_gram: Optional[float] = None
    gold_rate_per_gram: Optional[float] = None
    total_price: Optional[float] = None
    images: Optional[List[str]] = None
    description: Optional[str] = None
    is_available: Optional[bool] = None


class ProductResponse(ProductBase):
    """Schema for product response."""
    id: int
    is_available: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class ProductListResponse(BaseModel):
    """Schema for product list response."""
    total: int
    products: List[ProductResponse]


# =============================================================================
# Lead Schemas
# =============================================================================

class LeadBase(BaseModel):
    """Base lead schema."""
    name: str = Field(..., description="Customer name")
    phone: str = Field(..., description="Customer phone number")
    city: Optional[str] = Field(None, description="Customer city")
    interest: Optional[str] = Field(None, description="Product interest")
    budget_range: Optional[str] = Field(None, description="Budget range")
    source: LeadSource = Field(LeadSource.WEB, description="Lead source")


class LeadCreate(LeadBase):
    """Schema for creating a lead."""
    pass


class LeadUpdate(BaseModel):
    """Schema for updating a lead."""
    name: Optional[str] = None
    phone: Optional[str] = None
    city: Optional[str] = None
    interest: Optional[str] = None
    budget_range: Optional[str] = None
    source: Optional[LeadSource] = None
    status: Optional[LeadStatus] = None
    lead_score: Optional[float] = None
    assigned_to: Optional[str] = None
    notes: Optional[str] = None


class LeadResponse(LeadBase):
    """Schema for lead response."""
    id: int
    status: LeadStatus
    lead_score: Optional[float]
    assigned_to: Optional[str]
    notes: Optional[str]
    otp_verified: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class LeadListResponse(BaseModel):
    """Schema for lead list response."""
    total: int
    leads: List[LeadResponse]


class OTPVerifyRequest(BaseModel):
    """Schema for OTP verification request."""
    lead_id: int = Field(..., description="Lead ID")
    otp: str = Field(..., description="OTP code")


class OTPResponse(BaseModel):
    """Schema for OTP response."""
    success: bool
    message: str


# =============================================================================
# Chat Schemas
# =============================================================================

class ChatMessageRequest(BaseModel):
    """Schema for chat message request."""
    message: str = Field(..., description="User message")
    session_id: Optional[str] = Field(None, description="Session ID")
    language: LanguageType = Field(LanguageType.ENGLISH, description="Language preference")
    lead_id: Optional[int] = Field(None, description="Lead ID if known")


class ChatMessageResponse(BaseModel):
    """Schema for chat message response."""
    response: str = Field(..., description="AI response")
    session_id: str = Field(..., description="Session ID")
    intent: Optional[str] = Field(None, description="Detected intent")
    language: LanguageType = Field(LanguageType.ENGLISH, description="Response language")
    leads: Optional[LeadResponse] = Field(None, description="Captured lead info")
    products: Optional[List[ProductResponse]] = Field(None, description="Recommended products")


class ChatHistoryResponse(BaseModel):
    """Schema for chat history response."""
    session_id: str
    messages: List[dict]


# =============================================================================
# Branch Schemas
# =============================================================================

class BranchBase(BaseModel):
    """Base branch schema."""
    name: str = Field(..., description="Branch name")
    address: str = Field(..., description="Branch address")
    city: str = Field(..., description="Branch city")
    state: str = Field(..., description="Branch state")
    phone: str = Field(..., description="Branch phone")
    timing: str = Field(..., description="Branch timing")
    latitude: float = Field(..., description="Branch latitude")
    longitude: float = Field(..., description="Branch longitude")


class BranchCreate(BranchBase):
    """Schema for creating a branch."""
    pass


class BranchResponse(BranchBase):
    """Schema for branch response."""
    id: int
    is_active: bool
    
    model_config = ConfigDict(from_attributes=True)


class BranchListResponse(BaseModel):
    """Schema for branch list response."""
    total: int
    branches: List[BranchResponse]


# =============================================================================
# FAQ Schemas
# =============================================================================

class FAQBase(BaseModel):
    """Base FAQ schema."""
    question: str = Field(..., description="Question")
    answer: str = Field(..., description="Answer")
    category: Optional[str] = Field(None, description="FAQ category")
    keywords: Optional[List[str]] = Field(None, description="Keywords")
    language: LanguageType = Field(LanguageType.ENGLISH, description="Language")


class FAQCreate(FAQBase):
    """Schema for creating a FAQ."""
    pass


class FAQResponse(FAQBase):
    """Schema for FAQ response."""
    id: int
    is_active: bool
    
    model_config = ConfigDict(from_attributes=True)


class FAQListResponse(BaseModel):
    """Schema for FAQ list response."""
    total: int
    faqs: List[FAQResponse]


# =============================================================================
# Gold Rate Schemas
# =============================================================================

class GoldRateBase(BaseModel):
    """Base gold rate schema."""
    purity: PurityType = Field(..., description="Gold purity")
    rate_per_gram: float = Field(..., description="Rate per gram")
    effective_date: datetime = Field(..., description="Effective date")


class GoldRateCreate(GoldRateBase):
    """Schema for creating a gold rate."""
    pass


class GoldRateResponse(GoldRateBase):
    """Schema for gold rate response."""
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class GoldRateListResponse(BaseModel):
    """Schema for gold rate list response."""
    rates: List[GoldRateResponse]


# =============================================================================
# Admin Schemas
# =============================================================================

class AdminLoginRequest(BaseModel):
    """Schema for admin login request."""
    username: str = Field(..., description="Admin username")
    password: str = Field(..., description="Admin password")


class AdminLoginResponse(BaseModel):
    """Schema for admin login response."""
    access_token: str
    token_type: str = "bearer"
    username: str


class DashboardStats(BaseModel):
    """Schema for dashboard statistics."""
    total_leads: int
    leads_today: int
    leads_contacted: int
    leads_converted: int
    top_questions: List[dict]
    sales_alerts: int
    high_intent_leads: int


class SalesAlertResponse(BaseModel):
    """Schema for sales alert response."""
    id: int
    lead_id: int
    alert_type: str
    message: str
    is_resolved: bool
    created_at: datetime
    lead: Optional[LeadResponse] = None
    
    model_config = ConfigDict(from_attributes=True)


# =============================================================================
# Product Recommendation Schemas
# =============================================================================

class ProductRecommendationRequest(BaseModel):
    """Schema for product recommendation request."""
    budget: float = Field(..., description="Customer budget")
    category: Optional[ProductCategory] = Field(None, description="Preferred category")
    purpose: Optional[str] = Field(None, description="Purpose (investment, bridal, gifting)")


class ProductRecommendationResponse(BaseModel):
    """Schema for product recommendation response."""
    budget: float
    recommendations: List[ProductResponse]
    message: str


# =============================================================================
# Error Schemas
# =============================================================================

class ErrorResponse(BaseModel):
    """Schema for error response."""
    error: str
    detail: Optional[str] = None


class ValidationErrorResponse(ErrorResponse):
    """Schema for validation error response."""
    errors: List[dict]
