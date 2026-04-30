"""
SriStar Gold Assistant - Lead API Router
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from datetime import datetime, timedelta

from database import get_db, Lead, ChatLog
from schemas import (
    LeadCreate,
    LeadUpdate,
    LeadResponse,
    LeadListResponse,
    OTPVerifyRequest,
    OTPResponse,
)
from services.lead_scoring import get_lead_scorer, get_intent_detector
from services.sales_alert import get_alert_manager
from utils import encrypt_phone, decrypt_phone, generate_otp, verify_otp, calculate_lead_score, hash_password


# Create router
router = APIRouter(prefix="/api/leads", tags=["Leads"])


# =============================================================================
# Lead Endpoints
# =============================================================================

@router.post("/capture", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
async def capture_lead(
    lead_data: LeadCreate,
    db: AsyncSession = Depends(get_db)
):
    """Capture a new lead."""
    
    # Encrypt phone number
    encrypted_phone = encrypt_phone(lead_data.phone)
    
    # Create lead
    lead = Lead(
        name=lead_data.name,
        phone=encrypted_phone,
        city=lead_data.city,
        interest=lead_data.interest,
        budget_range=lead_data.budget_range,
        source=lead_data.source.value,
        status="new",
        otp_verified=False
    )
    
    db.add(lead)
    await db.commit()
    await db.refresh(lead)
    
    # Generate OTP for verification (would send via SMS in production)
    otp = generate_otp()
    # In production: send_otp_via_sms(lead.phone, otp)
    
    # Calculate initial lead score
    lead_scorer = get_lead_scorer(db)
    await lead_scorer.calculate_score(lead.id)
    
    return LeadResponse(
        id=lead.id,
        name=lead.name,
        phone=lead_data.phone,  # Return plain phone for display
        city=lead.city,
        interest=lead.interest,
        budget_range=lead.budget_range,
        source=lead.source,
        status=lead.status,
        lead_score=lead.lead_score,
        assigned_to=lead.assigned_to,
        notes=lead.notes,
        otp_verified=lead.otp_verified,
        created_at=lead.created_at,
        updated_at=lead.updated_at
    )


@router.post("/verify-otp", response_model=OTPResponse)
async def verify_lead_otp(
    request: OTPVerifyRequest,
    db: AsyncSession = Depends(get_db)
):
    """Verify lead OTP."""
    
    # Verify OTP
    if not verify_otp(request.otp):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OTP"
        )
    
    # Get lead
    lead = await db.get(Lead, request.lead_id)
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    # Mark as verified
    lead.otp_verified = True
    await db.commit()
    
    return OTPResponse(
        success=True,
        message="OTP verified successfully"
    )


@router.get("", response_model=LeadListResponse)
async def list_leads(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status_filter: Optional[str] = Query(None, alias="status"),
    city: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """List all leads with optional filters."""
    
    # Build query
    query = select(Lead).order_by(desc(Lead.created_at))
    
    # Apply filters
    if status_filter:
        query = query.where(Lead.status == status_filter)
    if city:
        query = query.where(Lead.city == city)
    
    # Get total count
    result = await db.execute(query)
    total = len(result.scalars().all())
    
    # Apply pagination
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    leads = result.scalars().all()
    
    # Decrypt phone numbers for response
    lead_responses = []
    for lead in leads:
        try:
            decrypted_phone = decrypt_phone(lead.phone)
        except:
            decrypted_phone = "****"
        
        lead_responses.append(LeadResponse(
            id=lead.id,
            name=lead.name,
            phone=decrypted_phone,
            city=lead.city,
            interest=lead.interest,
            budget_range=lead.budget_range,
            source=lead.source,
            status=lead.status,
            lead_score=lead.lead_score,
            assigned_to=lead.assigned_to,
            notes=lead.notes,
            otp_verified=lead.otp_verified,
            created_at=lead.created_at,
            updated_at=lead.updated_at
        ))
    
    return LeadListResponse(
        total=total,
        leads=lead_responses
    )


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get lead by ID."""
    
    lead = await db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    # Decrypt phone
    try:
        decrypted_phone = decrypt_phone(lead.phone)
    except:
        decrypted_phone = "****"
    
    return LeadResponse(
        id=lead.id,
        name=lead.name,
        phone=decrypted_phone,
        city=lead.city,
        interest=lead.interest,
        budget_range=lead.budget_range,
        source=lead.source,
        status=lead.status,
        lead_score=lead.lead_score,
        assigned_to=lead.assigned_to,
        notes=lead.notes,
        otp_verified=lead.otp_verified,
        created_at=lead.created_at,
        updated_at=lead.updated_at
    )


@router.put("/{lead_id}", response_model=LeadResponse)
async def update_lead(
    lead_id: int,
    lead_data: LeadUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update lead information."""
    
    lead = await db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    # Update fields
    update_data = lead_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(lead, field, value)
    
    await db.commit()
    await db.refresh(lead)
    
    # Decrypt phone
    try:
        decrypted_phone = decrypt_phone(lead.phone)
    except:
        decrypted_phone = "****"
    
    return LeadResponse(
        id=lead.id,
        name=lead.name,
        phone=decrypted_phone,
        city=lead.city,
        interest=lead.interest,
        budget_range=lead.budget_range,
        source=lead.source,
        status=lead.status,
        lead_score=lead.lead_score,
        assigned_to=lead.assigned_to,
        notes=lead.notes,
        otp_verified=lead.otp_verified,
        created_at=lead.created_at,
        updated_at=lead.updated_at
    )


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lead(
    lead_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete a lead."""
    
    lead = await db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    await db.delete(lead)
    await db.commit()
    
    return None


# =============================================================================
# Lead Statistics
# =============================================================================

@router.get("/stats/summary")
async def get_lead_stats(
    db: AsyncSession = Depends(get_db)
):
    """Get lead statistics."""
    
    # Get all leads
    result = await db.execute(select(Lead))
    all_leads = result.scalars().all()
    
    total = len(all_leads)
    
    # Today's leads
    today = datetime.now().date()
    today_leads = [
        lead for lead in all_leads 
        if lead.created_at.date() == today
    ]
    
    # Status breakdown
    status_counts = {}
    for lead in all_leads:
        status_counts[lead.status] = status_counts.get(lead.status, 0) + 1
    
    # High intent leads (score > 70)
    high_intent = [
        lead for lead in all_leads 
        if lead.lead_score and lead.lead_score >= 70
    ]
    
    return {
        "total_leads": total,
        "leads_today": len(today_leads),
        "by_status": status_counts,
        "high_intent_count": len(high_intent),
        "conversion_rate": (
            status_counts.get("converted", 0) / total * 100 
            if total > 0 else 0
        )
    }
