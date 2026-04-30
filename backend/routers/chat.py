"""
SriStar Gold Assistant - Chat API Router
"""

import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db, ChatLog, Lead
from schemas import (
    ChatMessageRequest,
    ChatMessageResponse,
    ChatHistoryResponse,
    LanguageType,
)
from services.rag_chatbot import RAGChatbot, get_chatbot
from services.lead_scoring import get_lead_scorer, get_intent_detector
from services.product_recommender import get_recommender
from utils import is_spam_message, detect_intent


# Create router
router = APIRouter(prefix="/api/chat", tags=["Chat"])


# =============================================================================
# Chat Endpoints
# =============================================================================

@router.post("/message", response_model=ChatMessageResponse)
async def send_message(
    request: ChatMessageRequest,
    db: AsyncSession = Depends(get_db)
):
    """Send a message to the chatbot and get a response."""
    
    # Check for spam
    if is_spam_message(request.message):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message contains spam content"
        )
    
    # Generate session ID if not provided
    session_id = request.session_id or str(uuid.uuid4())
    
    # Get chatbot instance
    chatbot = get_chatbot()
    
    # Process message
    response_data = await chatbot.chat(
        message=request.message,
        session_id=session_id,
        language=request.language.value,
        lead_info={"lead_id": request.lead_id} if request.lead_id else None
    )
    
    # Log the conversation
    chat_log = ChatLog(
        session_id=session_id,
        lead_id=request.lead_id,
        message=request.message,
        response=response_data["response"],
        intent=response_data["intent"],
        language=request.language.value
    )
    db.add(chat_log)
    await db.commit()
    
    # Check for product recommendation intent
    products = None
    if "recommend" in request.message.lower() or "under" in request.message.lower():
        # Try to extract budget from message
        budget = extract_budget_from_message(request.message)
        if budget:
            recommender = get_recommender(db)
            recommendations = await recommender.get_recommendations(
                budget=budget,
                limit=3
            )
            products = recommendations.get("recommendations", [])
    
    # Check for lead capture intent
    lead_response = None
    if any(keyword in request.message.lower() for keyword in ["contact", "call me", "interested", "buy"]):
        # Return lead form prompt
        pass
    
    # Detect intent for sales alert
    lead_id = request.lead_id
    if lead_id and request.lead_id:
        intent_detector = get_intent_detector(db)
        lead = await db.get(Lead, request.lead_id)
        await intent_detector.check_and_create_alert(
            lead_id=request.lead_id,
            message=request.message,
            budget=lead.budget_range if lead else None
        )
    
    return ChatMessageResponse(
        response=response_data["response"],
        session_id=session_id,
        intent=response_data.get("intent"),
        language=request.language,
        products=products
    )


@router.get("/history/{session_id}", response_model=ChatHistoryResponse)
async def get_chat_history(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get chat history for a session."""
    
    result = await db.execute(
        select(ChatLog).where(
            ChatLog.session_id == session_id
        ).order_by(ChatLog.created_at)
    )
    
    chat_logs = result.scalars().all()
    
    messages = [
        {
            "id": log.id,
            "message": log.message,
            "response": log.response,
            "intent": log.intent,
            "created_at": log.created_at.isoformat()
        }
        for log in chat_logs
    ]
    
    return ChatHistoryResponse(
        session_id=session_id,
        messages=messages
    )


@router.post("/reset")
async def reset_conversation(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Reset conversation for a session."""
    
    # Clear conversation memory
    chatbot = get_chatbot()
    chatbot.reset_conversation()
    
    return {"message": "Conversation reset successfully", "session_id": session_id}


# =============================================================================
# Helper Functions
# =============================================================================

def extract_budget_from_message(message: str) -> Optional[float]:
    """Extract budget from message text."""
    
    import re
    
    # Common budget patterns
    patterns = [
        r"under\s*₹?(\d+,?\d*)",  # "under ₹50,000"
        r"₹?(\d+,?\d+)",           # "₹50,000"
        r"(\d+)\s*lakh",           # "1 lakh"
        r"budget[:\s]*₹?(\d+,?\d+)",  # "budget: ₹50,000"
        r"(\d+),000",              # "50,000"
    ]
    
    for pattern in patterns:
        match = re.search(pattern, message.lower())
        if match:
            value = match.group(1).replace(",", "")
            
            # Convert lakhs
            if "lakh" in message.lower():
                return float(value) * 100000
            
            return float(value)
    
    return None
