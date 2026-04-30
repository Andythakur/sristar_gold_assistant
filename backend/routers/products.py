"""
SriStar Gold Assistant - Product API Router
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, or_

from database import get_db, Product, GoldRate, Branch
from schemas import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
    GoldRateResponse,
    GoldRateListResponse,
    ProductRecommendationRequest,
    ProductRecommendationResponse,
    BranchListResponse,
    BranchResponse,
)
from services.product_recommender import get_recommender


# Create routers
router = APIRouter(prefix="/api/products", tags=["Products"])
gold_rate_router = APIRouter(prefix="/api/gold-rates", tags=["Gold Rates"])
branch_router = APIRouter(prefix="/api/branches", tags=["Branches"])


# =============================================================================
# Product Endpoints
# =============================================================================

@router.get("", response_model=ProductListResponse)
async def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    purity: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    db: AsyncSession = Depends(get_db)
):
    """List all products with optional filters."""
    
    # Build query
    query = select(Product).where(Product.is_available == True)
    
    # Apply filters
    if category:
        query = query.where(Product.category == category)
    if purity:
        query = query.where(Product.purity == purity)
    if min_price:
        query = query.where(Product.total_price >= min_price)
    if max_price:
        query = query.where(Product.total_price <= max_price)
    
    # Get total count
    result = await db.execute(query)
    total = len(result.scalars().all())
    
    # Apply pagination
    query = query.order_by(desc(Product.total_price)).offset(skip).limit(limit)
    result = await db.execute(query)
    products = result.scalars().all()
    
    return ProductListResponse(
        total=total,
        products=[
            ProductResponse(
                id=p.id,
                name=p.name,
                category=p.category,
                sub_category=p.sub_category,
                purity=p.purity,
                weight_grams=p.weight_grams,
                making_charge_per_gram=p.making_charge_per_gram,
                gold_rate_per_gram=p.gold_rate_per_gram,
                total_price=p.total_price,
                images=p.images,
                description=p.description,
                is_available=p.is_available,
                created_at=p.created_at,
                updated_at=p.updated_at
            )
            for p in products
        ]
    )


@router.get("/recommend", response_model=ProductRecommendationResponse)
async def recommend_products(
    request: ProductRecommendationRequest,
    db: AsyncSession = Depends(get_db)
):
    """Get product recommendations based on budget."""
    
    recommender = get_recommender(db)
    result = await recommender.get_recommendations(
        budget=request.budget,
        category=request.category.value if request.category else None,
        purpose=request.purpose,
        limit=5
    )
    
    return ProductRecommendationResponse(
        budget=request.budget,
        recommendations=[
            ProductResponse(
                id=p["id"],
                name=p["name"],
                category=p["category"],
                purity=p["purity"],
                weight_grams=p["weight_grams"],
                total_price=p["total_price"],
                description=p.get("description"),
                is_available=True,
                created_at=None,
                updated_at=None
            )
            for p in result["recommendations"]
        ],
        message=result["message"]
    )


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get product by ID."""
    
    product = await db.get(Product, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return ProductResponse(
        id=product.id,
        name=product.name,
        category=product.category,
        sub_category=product.sub_category,
        purity=product.purity,
        weight_grams=product.weight_grams,
        making_charge_per_gram=product.making_charge_per_gram,
        gold_rate_per_gram=product.gold_rate_per_gram,
        total_price=product.total_price,
        images=product.images,
        description=product.description,
        is_available=product.is_available,
        created_at=product.created_at,
        updated_at=product.updated_at
    )


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new product."""
    
    product = Product(
        name=product_data.name,
        category=product_data.category.value,
        sub_category=product_data.sub_category,
        purity=product_data.purity.value,
        weight_grams=product_data.weight_grams,
        making_charge_per_gram=product_data.making_charge_per_gram,
        gold_rate_per_gram=product_data.gold_rate_per_gram,
        total_price=product_data.total_price,
        images=product_data.images,
        description=product_data.description
    )
    
    db.add(product)
    await db.commit()
    await db.refresh(product)
    
    return ProductResponse(
        id=product.id,
        name=product.name,
        category=product.category,
        sub_category=product.sub_category,
        purity=product.purity,
        weight_grams=product.weight_grams,
        making_charge_per_gram=product.making_charge_per_gram,
        gold_rate_per_gram=product.gold_rate_per_gram,
        total_price=product.total_price,
        images=product.images,
        description=product.description,
        is_available=product.is_available,
        created_at=product.created_at,
        updated_at=product.updated_at
    )


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a product."""
    
    product = await db.get(Product, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Update fields
    update_data = product_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(product, field, value)
    
    await db.commit()
    await db.refresh(product)
    
    return ProductResponse(
        id=product.id,
        name=product.name,
        category=product.category,
        sub_category=product.sub_category,
        purity=product.purity,
        weight_grams=product.weight_grams,
        making_charge_per_gram=product.making_charge_per_gram,
        gold_rate_per_gram=product.gold_rate_per_gram,
        total_price=product.total_price,
        images=product.images,
        description=product.description,
        is_available=product.is_available,
        created_at=product.created_at,
        updated_at=product.updated_at
    )


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete a product."""
    
    product = await db.get(Product, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    product.is_available = False
    await db.commit()
    
    return None


# =============================================================================
# Gold Rate Endpoints
# =============================================================================

@gold_rate_router.get("/current", response_model=GoldRateListResponse)
async def get_current_gold_rates(
    db: AsyncSession = Depends(get_db)
):
    """Get current gold rates."""
    
    result = await db.execute(
        select(GoldRate).order_by(GoldRate.purity)
    )
    rates = result.scalars().all()
    
    return GoldRateListResponse(
        rates=[
            GoldRateResponse(
                id=r.id,
                purity=r.purity,
                rate_per_gram=r.rate_per_gram,
                effective_date=r.effective_date,
                created_at=r.created_at
            )
            for r in rates
        ]
    )


@gold_rate_router.post("", response_model=GoldRateResponse, status_code=status.HTTP_201_CREATED)
async def create_gold_rate(
    purity: str,
    rate_per_gram: float,
    db: AsyncSession = Depends(get_db)
):
    """Update gold rate."""
    
    from datetime import datetime
    
    gold_rate = GoldRate(
        purity=purity,
        rate_per_gram=rate_per_gram,
        effective_date=datetime.now().date()
    )
    
    db.add(gold_rate)
    await db.commit()
    await db.refresh(gold_rate)
    
    return GoldRateResponse(
        id=gold_rate.id,
        purity=gold_rate.purity,
        rate_per_gram=gold_rate.rate_per_gram,
        effective_date=gold_rate.effective_date,
        created_at=gold_rate.created_at
    )


# =============================================================================
# Branch Endpoints
# =============================================================================

@branch_router.get("", response_model=BranchListResponse)
async def list_branches(
    city: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """List all branches."""
    
    query = select(Branch).where(Branch.is_active == True)
    
    if city:
        query = query.where(Branch.city == city)
    
    result = await db.execute(query)
    branches = result.scalars().all()
    
    return BranchListResponse(
        total=len(branches),
        branches=[
            BranchResponse(
                id=b.id,
                name=b.name,
                address=b.address,
                city=b.city,
                state=b.state,
                phone=b.phone,
                timing=b.timing,
                latitude=b.latitude,
                longitude=b.longitude,
                is_active=b.is_active
            )
            for b in branches
        ]
    )


@branch_router.get("/nearest")
async def get_nearest_branch(
    latitude: float = Query(...),
    longitude: float = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Get nearest branch to given coordinates."""
    
    from sqlalchemy import func
    
    # Simple distance calculation (not accurate for production)
    result = await db.execute(
        select(Branch).where(Branch.is_active == True)
    )
    branches = result.scalars().all()
    
    if not branches:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No branches found"
        )
    
    # Calculate approximate distance for each branch
    branch_distances = []
    for branch in branches:
        if branch.latitude and branch.longitude:
            # Simple Euclidean distance (not geodesic)
            import math
            distance = math.sqrt(
                (branch.latitude - latitude) ** 2 + 
                (branch.longitude - longitude) ** 2
            )
            branch_distances.append((distance, branch))
    
    # Sort by distance
    branch_distances.sort(key=lambda x: x[0])
    nearest = branch_distances[0][1]
    
    return {
        "name": nearest.name,
        "address": nearest.address,
        "city": nearest.city,
        "phone": nearest.phone,
        "timing": nearest.timing,
        "distance_km": round(branch_distances[0][0] * 111, 2)  # Rough conversion
    }
