"""
SriStar Gold Assistant - Sales Alert Service
"""

from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from database import SalesAlert, Lead


# =============================================================================
# Alert Types
# =============================================================================

ALERT_TYPES = {
    "high_intent": {
        "priority": "high",
        "description": "Customer showing high purchase intent",
    },
    "price_inquiry": {
        "priority": "medium",
        "description": "Customer asking about prices multiple times",
    },
    "visit_request": {
        "priority": "high",
        "description": "Customer wants to visit store",
    },
    "budget_above_1lakh": {
        "priority": "high",
        "description": "Customer with budget above ₹1 lakh",
    },
    "emi_inquiry": {
        "priority": "medium",
        "description": "Customer inquiring about EMI",
    },
}


# =============================================================================
# Sales Alert Manager
# =============================================================================

class SalesAlertManager:
    """Manage sales alerts for high-intent leads."""
    
    def __init__(self, db_session: AsyncSession):
        self.db = db_session
    
    async def create_alert(
        self,
        lead_id: int,
        alert_type: str,
        message: str
    ) -> SalesAlert:
        """Create a new sales alert."""
        
        alert = SalesAlert(
            lead_id=lead_id,
            alert_type=alert_type,
            message=message,
            is_resolved=False
        )
        
        self.db.add(alert)
        await self.db.commit()
        await self.db.refresh(alert)
        
        return alert
    
    async def get_unresolved_alerts(
        self,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Get all unresolved alerts."""
        
        result = await self.db.execute(
            select(SalesAlert, Lead).join(
                Lead, SalesAlert.lead_id == Lead.id
            ).where(
                SalesAlert.is_resolved == False
            ).order_by(
                SalesAlert.created_at.desc()
            ).limit(limit)
        )
        
        alerts = []
        for alert, lead in result.all():
            alerts.append({
                "id": alert.id,
                "lead_id": lead.id,
                "lead_name": lead.name,
                "lead_phone": lead.phone,
                "lead_city": lead.city,
                "alert_type": alert.alert_type,
                "message": alert.message,
                "priority": ALERT_TYPES.get(alert.alert_type, {}).get("priority", "medium"),
                "created_at": alert.created_at.isoformat(),
            })
        
        return alerts
    
    async def resolve_alert(self, alert_id: int) -> bool:
        """Mark an alert as resolved."""
        
        result = await self.db.execute(
            select(SalesAlert).where(SalesAlert.id == alert_id)
        )
        alert = result.scalar_one_or_none()
        
        if alert:
            alert.is_resolved = True
            await self.db.commit()
            return True
        
        return False
    
    async def get_alerts_by_priority(
        self,
        priority: str
    ) -> List[Dict[str, Any]]:
        """Get alerts by priority level."""
        
        result = await self.db.execute(
            select(SalesAlert, Lead).join(
                Lead, SalesAlert.lead_id == Lead.id
            ).where(
                and_(
                    SalesAlert.is_resolved == False,
                    SalesAlert.alert_type.in_([
                        at for at, info in ALERT_TYPES.items()
                        if info.get("priority") == priority
                    ])
                )
            ).order_by(
                SalesAlert.created_at.desc()
            )
        )
        
        alerts = []
        for alert, lead in result.all():
            alerts.append({
                "id": alert.id,
                "lead_id": lead.id,
                "lead_name": lead.name,
                "lead_phone": lead.phone,
                "alert_type": alert.alert_type,
                "message": alert.message,
                "created_at": alert.created_at.isoformat(),
            })
        
        return alerts
    
    async def get_alert_count(self) -> Dict[str, int]:
        """Get alert counts by status."""
        
        # Total unresolved
        result = await self.db.execute(
            select(SalesAlert).where(SalesAlert.is_resolved == False)
        )
        total = len(result.scalars().all())
        
        # High priority
        high_priority_types = [
            at for at, info in ALERT_TYPES.items()
            if info.get("priority") == "high"
        ]
        result = await self.db.execute(
            select(SalesAlert).where(
                and_(
                    SalesAlert.is_resolved == False,
                    SalesAlert.alert_type.in_(high_priority_types)
                )
            )
        )
        high = len(result.scalars().all())
        
        return {
            "total": total,
            "high_priority": high,
            "resolved": 0,  # Could calculate if needed
        }


# =============================================================================
# Notification Service (Placeholder for future integration)
# =============================================================================

class NotificationService:
    """Send notifications for sales alerts."""
    
    def __init__(self):
        self.enabled = False
    
    async def send_alert_notification(
        self,
        alert: Dict[str, Any]
    ) -> bool:
        """Send notification for new sales alert."""
        
        # Placeholder for email/SMS/WhatsApp notification
        # In production, integrate with:
        # - SendGrid for email
        # - Twilio for SMS
        # - WhatsApp Business API
        
        if not self.enabled:
            return False
        
        message = f"New {alert['alert_type']} alert: {alert['message']}"
        
        # Send notification
        # await send_email(to="sales@sristargold.com", message=message)
        
        return True
    
    async def send_lead_assignment_notification(
        self,
        lead: Dict[str, Any],
        assigned_to: str
    ) -> bool:
        """Send notification when lead is assigned."""
        
        if not self.enabled:
            return False
        
        message = f"New lead assigned: {lead['name']} - {lead['interest']}"
        
        # Send notification
        # await send_email(to=assigned_to, message=message)
        
        return True


# =============================================================================
# Factory Functions
# =============================================================================

def get_alert_manager(db_session: AsyncSession) -> SalesAlertManager:
    """Get sales alert manager instance."""
    return SalesAlertManager(db_session)


def get_notification_service() -> NotificationService:
    """Get notification service instance."""
    return NotificationService()
