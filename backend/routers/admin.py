"""
SriStar Gold Assistant - Admin API Router
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from datetime import datetime, timedelta
from datetime import date

from database import get_db, AdminUser, Lead, ChatLog, SalesAlert, FAQ
from schemas import (
    AdminLoginRequest,
    AdminLoginResponse,
    DashboardStats,
    SalesAlertResponse,
)
from utils import create_jwt_token, decode_jwt_token, verify_password, hash_password


# Create router
router = APIRouter(prefix="/api/admin", tags=["Admin"])


# =============================================================================
# Authentication
# =============================================================================

async def get_current_admin(
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_db)
) -> AdminUser:
    """Get current admin user from JWT token."""
    
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    token = authorization.replace("Bearer ", "")
    
    try:
        payload = decode_jwt_token(token)
        username = payload.get("sub")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    # Get admin user
    result = await db.execute(
        select(AdminUser).where(AdminUser.username == username)
    )
    admin = result.scalar_one_or_none()
    
    if not admin or not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    return admin


# =============================================================================
# Admin Login
# =============================================================================

@router.post("/login", response_model=AdminLoginResponse)
async def admin_login(
    credentials: AdminLoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """Admin login."""
    
    # Get admin user
    result = await db.execute(
        select(AdminUser).where(AdminUser.username == credentials.username)
    )
    admin = result.scalar_one_or_none()
    
    if not admin or not verify_password(credentials.password, admin.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    if not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled"
        )
    
    # Create JWT token
    token = create_jwt_token({"sub": admin.username})
    
    return AdminLoginResponse(
        access_token=token,
        username=admin.username
    )


# =============================================================================
# Dashboard
# =============================================================================

@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin)
):
    """Get dashboard statistics."""
    
    # Total leads
    total_result = await db.execute(select(Lead))
    total_leads = len(total_result.scalars().all())
    
    # Today's leads
    today = datetime.now().date()
    today_result = await db.execute(
        select(Lead).where(
            func.date(Lead.created_at) == today
        )
    )
    leads_today = len(today_result.scalars().all())
    
    # Contacted leads
    contacted_result = await db.execute(
        select(Lead).where(Lead.status == "contacted")
    )
    leads_contacted = len(contacted_result.scalars().all())
    
    # Converted leads
    converted_result = await db.execute(
        select(Lead).where(Lead.status == "converted")
    )
    leads_converted = len(converted_result.scalars().all())
    
    # Top questions from chat logs
    chat_result = await db.execute(
        select(ChatLog.message, func.count(ChatLog.id).label('count'))
        .group_by(ChatLog.message)
        .order_by(desc('count'))
        .limit(10)
    )
    top_questions = [
        {"question": row[0], "count": row[1]}
        for row in chat_result.all()
    ]
    
    # Sales alerts count
    alerts_result = await db.execute(
        select(SalesAlert).where(SalesAlert.is_resolved == False)
    )
    sales_alerts = len(alerts_result.scalars().all())
    
    # High intent leads (score > 70)
    high_intent_result = await db.execute(
        select(Lead).where(Lead.lead_score >= 70)
    )
    high_intent_leads = len(high_intent_result.scalars().all())
    
    return DashboardStats(
        total_leads=total_leads,
        leads_today=leads_today,
        leads_contacted=leads_contacted,
        leads_converted=leads_converted,
        top_questions=top_questions,
        sales_alerts=sales_alerts,
        high_intent_leads=high_intent_leads
    )


# =============================================================================
# Sales Alerts
# =============================================================================

@router.get("/alerts", response_model=List[SalesAlertResponse])
async def get_sales_alerts(
    skip: int = 0,
    limit: int = 20,
    resolved: bool = False,
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin)
):
    """Get sales alerts."""
    
    result = await db.execute(
        select(SalesAlert).where(
            SalesAlert.is_resolved == resolved
        ).order_by(
            desc(SalesAlert.created_at)
        ).offset(skip).limit(limit)
    )
    alerts = result.scalars().all()
    
    # Get lead info for each alert
    alert_responses = []
    for alert in alerts:
        lead_result = await db.get(Lead, alert.lead_id)
        lead = lead_result if lead_result else None
        
        alert_responses.append(SalesAlertResponse(
            id=alert.id,
            lead_id=alert.lead_id,
            alert_type=alert.alert_type,
            message=alert.message,
            is_resolved=alert.is_resolved,
            created_at=alert.created_at,
            lead=lead
        ))
    
    return alert_responses


@router.put("/alerts/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
async def resolve_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin)
):
    """Resolve a sales alert."""
    
    alert = await db.get(SalesAlert, alert_id)
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    alert.is_resolved = True
    await db.commit()
    
    return None


# =============================================================================
# FAQ Management
# =============================================================================

@router.get("/faqs")
async def list_faqs(
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin)
):
    """List all FAQs."""
    
    result = await db.execute(
        select(FAQ).where(FAQ.is_active == True)
    )
    faqs = result.scalars().all()
    
    return [
        {
            "id": f.id,
            "question": f.question,
            "answer": f.answer,
            "category": f.category,
            "language": f.language
        }
        for f in faqs
    ]


@router.post("/faqs")
async def create_faq(
    question: str,
    answer: str,
    category: str = None,
    language: str = "en",
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin)
):
    """Create a new FAQ."""
    
    faq = FAQ(
        question=question,
        answer=answer,
        category=category,
        language=language
    )
    
    db.add(faq)
    await db.commit()
    await db.refresh(faq)
    
    return {"id": faq.id, "message": "FAQ created successfully"}


@router.put("/faqs/{faq_id}")
async def update_faq(
    faq_id: int,
    question: str = None,
    answer: str = None,
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin)
):
    """Update an FAQ."""
    
    faq = await db.get(FAQ, faq_id)
    if not faq:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FAQ not found"
        )
    
    if question:
        faq.question = question
    if answer:
        faq.answer = answer
    
    await db.commit()
    
    return {"message": "FAQ updated successfully"}


# =============================================================================
# Lead Management
# =============================================================================

@router.post("/leads/{lead_id}/assign")
async def assign_lead(
    lead_id: int,
    assigned_to: str,
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin)
):
    """Assign a lead to a sales team member."""
    
    lead = await db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    lead.assigned_to = assigned_to
    await db.commit()
    
    return {"message": f"Lead assigned to {assigned_to}"}


@router.post("/leads/{lead_id}/status")
async def update_lead_status(
    lead_id: int,
    status: str,
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin)
):
    """Update lead status."""
    
    lead = await db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    lead.status = status
    await db.commit()
    
    return {"message": f"Lead status updated to {status}"}


# =============================================================================
# System Health
# =============================================================================

@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}
