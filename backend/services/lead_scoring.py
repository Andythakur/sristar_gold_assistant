"""
SriStar Gold Assistant - Lead Scoring Service
"""

from typing import Dict, Optional, Any
from datetime import datetime, timedelta
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import Lead, ChatLog, SalesAlert


# =============================================================================
# Lead Score Weights
# =============================================================================

SCORE_WEIGHTS = {
    # Budget Score (0-30)
    "budget": {
        "above_5lakh": 30,
        "1lakh_5lakh": 25,
        "50k_1lakh": 20,
        "20k_50k": 15,
        "under_20k": 10,
    },
    # Intent Score (0-40)
    "intent": {
        "price_query": 10,
        "buy_intent": 20,
        "visit_request": 15,
        "branch_query": 10,
        "product_interest": 15,
    },
    # Engagement Score (0-30)
    "engagement": {
        "detailed_message": 10,
        "question_asked": 10,
        "multiple_messages": 10,
    }
}


# =============================================================================
# High Intent Triggers
# =============================================================================

HIGH_INTENT_TRIGGERS = {
    "budget_above_1lakh": ["1 lakh", "100000", "above 1 lakh", "one lakh"],
    "multiple_price_queries": ["price", "rate", "cost", "rate today", "gold rate"],
    "visit_request": ["visit", "come to store", "branch", "location", "address"],
    "ready_to_buy": ["buy", "purchase", "book", "order", "reserve"],
    "emi_inquiry": ["emi", "installment", "monthly payment"],
}


# =============================================================================
# Lead Score Explanation
# =============================================================================

LEAD_SCORE_BRACKETS = {
    (80, 100): {"label": "Hot", "color": "red", "action": "Immediate follow-up"},
    (60, 79): {"label": "Warm", "color": "orange", "action": "Follow-up within 24 hours"},
    (40, 59): {"label": "Medium", "color": "yellow", "action": "Follow-up within 3 days"},
    (20, 39): {"label": "Cold", "color": "blue", "action": "Follow-up within 1 week"},
    (0, 19): {"label": "Nurture", "color": "gray", "action": "Add to newsletter"},
}


# =============================================================================
# Lead Score Calculator
# =============================================================================

class LeadScoreCalculator:
    """Calculate and manage lead scores."""
    
    def __init__(self, db_session: AsyncSession):
        self.db = db_session
    
    async def calculate_score(
        self,
        lead_id: int,
        last_message: Optional[str] = None
    ) -> float:
        """Calculate lead score."""
        
        # Get lead
        result = await self.db.execute(
            select(Lead).where(Lead.id == lead_id)
        )
        lead = result.scalar_one_or_none()
        
        if not lead:
            return 0.0
        
        # Calculate scores
        score = 0.0
        
        # Budget score
        score += self._calculate_budget_score(lead.budget_range)
        
        # Intent score from message
        if last_message:
            score += self._calculate_intent_score(last_message)
        
        # Engagement score from chat history
        score += await self._calculate_engagement_score(lead_id)
        
        # Update lead score
        lead.lead_score = score
        await self.db.commit()
        
        return score
    
    def _calculate_budget_score(self, budget_range: Optional[str]) -> float:
        """Calculate budget score."""
        if not budget_range:
            return 5.0
        
        budget_lower = budget_range.lower()
        
        for key, score in SCORE_WEIGHTS["budget"].items():
            if key in budget_lower:
                return score
        
        return 5.0
    
    def _calculate_intent_score(self, message: str) -> float:
        """Calculate intent score from message."""
        score = 0.0
        message_lower = message.lower()
        
        intent_keywords = {
            "price_query": ["price", "rate", "cost", "today gold"],
            "buy_intent": ["buy", "purchase", "order", "want to buy"],
            "visit_request": ["visit", "come", "store", "branch"],
            "branch_query": ["branch", "location", "address"],
            "product_interest": ["ring", "chain", "bangle", "jewellery"],
        }
        
        for intent, keywords in intent_keywords.items():
            if any(kw in message_lower for kw in keywords):
                score += SCORE_WEIGHTS["intent"][intent]
        
        return min(score, 40.0)
    
    async def _calculate_engagement_score(self, lead_id: int) -> float:
        """Calculate engagement score from chat history."""
        
        # Count messages
        result = await self.db.execute(
            select(func.count(ChatLog.id)).where(
                ChatLog.lead_id == lead_id
            )
        )
        message_count = result.scalar()
        
        score = 0.0
        
        if message_count >= 3:
            score += 10
        
        # Get last message
        result = await self.db.execute(
            select(ChatLog).where(
                ChatLog.lead_id == lead_id
            ).order_by(ChatLog.created_at.desc()).limit(1)
        )
        last_chat = result.scalar_one_or_none()
        
        if last_chat:
            if "?" in last_chat.message:
                score += 10
            if len(last_chat.message) > 50:
                score += 10
        
        return min(score, 30.0)
    
    def get_score_label(self, score: float) -> Dict[str, Any]:
        """Get score label and recommendation."""
        for (min_score, max_score), label_info in LEAD_SCORE_BRACKETS.items():
            if min_score <= score <= max_score:
                return label_info
        
        return LEAD_SCORE_BRACKETS[(0, 19)]


# =============================================================================
# High Intent Detector
# =============================================================================

class HighIntentDetector:
    """Detect high-intent leads for sales alerts."""
    
    def __init__(self, db_session: AsyncSession):
        self.db = db_session
    
    async def check_and_create_alert(
        self,
        lead_id: int,
        message: str,
        budget: Optional[str] = None
    ) -> Optional[SalesAlert]:
        """Check for high intent and create alert if needed."""
        
        is_high_intent = self._is_high_intent(message, budget)
        
        if is_high_intent:
            # Create sales alert
            alert = SalesAlert(
                lead_id=lead_id,
                alert_type="high_intent",
                message=self._generate_alert_message(message, budget)
            )
            self.db.add(alert)
            await self.db.commit()
            
            return alert
        
        return None
    
    def _is_high_intent(self, message: str, budget: Optional[str] = None) -> bool:
        """Check if lead is high intent."""
        
        # Check budget threshold
        if budget:
            budget_lower = budget.lower()
            if any(trigger in budget_lower for trigger in HIGH_INTENT_TRIGGERS["budget_above_1lakh"]):
                return True
        
        message_lower = message.lower()
        
        # Check other triggers
        trigger_categories = [
            "multiple_price_queries",
            "visit_request",
            "ready_to_buy",
            "emi_inquiry",
        ]
        
        for trigger in trigger_categories:
            if any(
                kw in message_lower 
                for kw in HIGH_INTENT_TRIGGERS[trigger]
            ):
                return True
        
        return False
    
    def _generate_alert_message(
        self,
        message: str,
        budget: Optional[str]
    ) -> str:
        """Generate alert message."""
        
        budget_text = budget if budget else "unknown budget"
        
        # Detect likely intent
        message_lower = message.lower()
        
        if any(kw in message_lower for kw in ["visit", "branch", "address"]):
            return f"Customer wants to visit store (budget: {budget_text})"
        elif any(kw in message_lower for kw in ["buy", "purchase", "order"]):
            return f"Customer ready to buy (budget: {budget_text})"
        elif any(kw in message_lower for kw in ["emi", "installment"]):
            return f"Customer inquiring about EMI (budget: {budget_text})"
        else:
            return f"High-intent customer (budget: {budget_text})"


# =============================================================================
# Factory Functions
# =============================================================================

def get_lead_scorer(db_session: AsyncSession) -> LeadScoreCalculator:
    """Get lead score calculator instance."""
    return LeadScoreCalculator(db_session)


def get_intent_detector(db_session: AsyncSession) -> HighIntentDetector:
    """Get high intent detector instance."""
    return HighIntentDetector(db_session)
