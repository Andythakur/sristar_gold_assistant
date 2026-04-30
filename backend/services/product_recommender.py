"""
SriStar Gold Assistant - Product Recommendation Service
"""

from typing import List, Dict, Optional, Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import Product


# =============================================================================
# Budget Categories
# =============================================================================

BUDGET_RANGES = {
    "budget_under_20k": {
        "min": 0,
        "max": 20000,
        "description": "Entry-level",
        "products": ["coins", "light rings", "small pendants"]
    },
    "budget_20k_50k": {
        "min": 20000,
        "max": 50000,
        "description": "Mid-range",
        "products": ["rings", "chains", "earrings", "pendants"]
    },
    "budget_50k_1lakh": {
        "min": 50000,
        "max": 100000,
        "description": "Premium",
        "products": ["chains", "bangles", "bridal sets"]
    },
    "budget_1lakh_5lakh": {
        "min": 100000,
        "max": 500000,
        "description": "Luxury",
        "products": ["heavy chains", "bangles", "bridal necklaces"]
    },
    "budget_above_5lakh": {
        "min": 500000,
        "max": float('inf'),
        "description": "Ultra-luxury",
        "products": ["bridal sets", "investment coins", "special collections"]
    }
}


# =============================================================================
# Purpose to Category Mapping
# =============================================================================

PURPOSE_CATEGORIES = {
    "investment": ["coin", "bar"],
    "bridal": ["bridal", "necklace", "bangle"],
    "gifting": ["ring", "pendant", "earring", "watch"],
    "daily wear": ["ring", "chain", "bangle", "earring"],
    "party wear": ["ring", "pendant", "earring", "bangle"],
    "office wear": ["ring", "chain", "earring"],
}


# =============================================================================
# Product Recommender Class
# =============================================================================

class ProductRecommender:
    """Product recommendation service for gold jewellery."""
    
    def __init__(self, db_session: AsyncSession):
        self.db = db_session
    
    async def get_recommendations(
        self,
        budget: float,
        category: Optional[str] = None,
        purpose: Optional[str] = None,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Get product recommendations based on budget and preferences."""
        
        # Determine budget range
        budget_range = self._get_budget_range(budget)
        
        # Determine categories to search
        categories = self._get_categories(category, purpose)
        
        # Get products from database
        products = await self._fetch_products(categories, budget, limit)
        
        # If no category-specific products, get any products in budget
        if not products and category is None:
            products = await self._fetch_products(None, budget, limit)
        
        # Generate response message
        message = self._generate_message(budget, budget_range, products)
        
        return {
            "budget": budget,
            "budget_range": budget_range.get("description"),
            "recommendations": products,
            "message": message
        }
    
    def _get_budget_range(self, budget: float) -> Dict[str, Any]:
        """Determine budget range."""
        for key, range_info in BUDGET_RANGES.items():
            if range_info["min"] <= budget <= range_info["max"]:
                return range_info
            elif budget > range_info["max"]:
                continue
        
        # Default to highest range
        return BUDGET_RANGES["budget_above_5lakh"]
    
    def _get_categories(
        self,
        category: Optional[str],
        purpose: Optional[str]
    ) -> List[str]:
        """Get categories to search based on preferences."""
        categories = []
        
        if category:
            categories.append(category.lower())
        
        if purpose and purpose.lower() in PURPOSE_CATEGORIES:
            categories.extend(PURPOSE_CATEGORIES[purpose.lower()])
        
        # If no specific category, include popular ones
        if not categories:
            categories = ["ring", "chain", "bangle", "coin"]
        
        return list(set(categories))  # Remove duplicates
    
    async def _fetch_products(
        self,
        categories: Optional[List[str]],
        budget: float,
        limit: int
    ) -> List[Dict[str, Any]]:
        """Fetch products from database."""
        
        # Build query
        query = select(Product).where(
            Product.is_available == True,
            Product.total_price <= budget * 1.2  # Allow 20% over budget
        )
        
        if categories:
            # Filter by categories
            category_conditions = [
                Product.category.like(f"%{cat}%") 
                for cat in categories
            ]
            from sqlalchemy import or_
            query = query.where(or_(*category_conditions))
        
        # Order by price (closest to budget first)
        query = query.order_by(Product.total_price.desc())
        
        # Limit results
        query = query.limit(limit)
        
        # Execute query
        result = await self.db.execute(query)
        products = result.scalars().all()
        
        # Convert to dict
        return [
            {
                "id": p.id,
                "name": p.name,
                "category": p.category,
                "purity": p.purity,
                "weight_grams": float(p.weight_grams) if p.weight_grams else 0,
                "total_price": float(p.total_price),
                "description": p.description,
            }
            for p in products
        ]
    
    def _generate_message(
        self,
        budget: float,
        budget_range: Dict[str, Any],
        products: List[Dict]
    ) -> str:
        """Generate recommendation message."""
        
        if not products:
            return f"We don't have products exactly in your budget of ₹{budget:,}. Please check our website for more options or visit our nearest branch."
        
        product_names = [p["name"] for p in products[:3]]
        message = f"Based on your budget of ₹{budget:,}, I recommend:\n\n"
        
        for i, product in enumerate(products[:3], 1):
            message += f"{i}. {product['name']} - ₹{product['total_price']:,.0f}"
            if product.get("weight_grams"):
                message += f" ({product['weight_grams']}g {product['purity']})"
            message += "\n"
        
        if len(products) > 3:
            message += f"\n...and {len(products) - 3} more options available!"
        
        message += "\n\nWould you like more details or to visit our store?"
        
        return message


# =============================================================================
# Recommendation Helper Functions
# =============================================================================

def suggest_category_by_budget(budget: float) -> str:
    """Suggest category based on budget."""
    if budget < 20000:
        return "coin"
    elif budget < 50000:
        return "ring"
    elif budget < 100000:
        return "chain"
    elif budget < 500000:
        return "bangle"
    else:
        return "bridal"


def get_purpose_recommendations(purpose: str) -> List[str]:
    """Get category recommendations by purpose."""
    return PURPOSE_CATEGORIES.get(purpose.lower(), [])


# =============================================================================
# Factory Function
# =============================================================================

def get_recommender(db_session: AsyncSession) -> ProductRecommender:
    """Get product recommender instance."""
    return ProductRecommender(db_session)
