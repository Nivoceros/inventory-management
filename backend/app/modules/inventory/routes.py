"""
Inventory management routes for CRUD operations on products.
All routes require JWT authentication.
Create/Update/Delete require ADMIN role.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import User, Product
from app.utils.dependencies import get_current_user, get_admin_user
from app.modules.inventory.schemas import (
    ProductCreateRequest,
    ProductUpdateRequest,
    ProductResponse,
    ProductListResponse
)


# Create inventory router
router = APIRouter(
    prefix="/inventory",
    tags=["Inventory"]
)


@router.get("/products", response_model=ProductListResponse)
async def list_products(
    skip: int = 0,
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get list of all products.
    Accessible to all authenticated users.
    
    Args:
        skip: Number of items to skip (for pagination)
        limit: Maximum number of items to return
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        ProductListResponse with paginated list of products
    """
    # Validate pagination parameters
    if skip < 0:
        skip = 0
    if limit < 1:
        limit = 10
    if limit > 100:
        limit = 100  # Max limit to prevent abuse
    
    # Query products
    products = db.query(Product).offset(skip).limit(limit).all()
    total = db.query(Product).count()
    
    return ProductListResponse(
        items=products,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific product by ID.
    Accessible to all authenticated users.
    
    Args:
        product_id: The product ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        ProductResponse with product details
        
    Raises:
        HTTPException 404: If product not found
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID {product_id} not found"
        )
    
    return product


@router.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    request: ProductCreateRequest,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    Create a new product.
    Only ADMIN users can create products.
    
    Args:
        request: Product creation data
        current_user: Current authenticated user (must be ADMIN)
        db: Database session
        
    Returns:
        ProductResponse with created product details
        
    Raises:
        HTTPException 400: If product name already exists
        HTTPException 403: If user is not ADMIN
    """
    # Check if product name already exists
    existing_product = db.query(Product).filter(Product.name == request.name).first()
    if existing_product:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Product with name '{request.name}' already exists"
        )
    
    # Validate quantity
    if request.quantity < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Quantity cannot be negative"
        )
    
    # Create product
    new_product = Product(
        name=request.name,
        description=request.description,
        quantity=request.quantity,
        created_by=current_user.id
    )
    
    # Save to database
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    
    return new_product


@router.put("/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    request: ProductUpdateRequest,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    Update a product.
    Only ADMIN users can update products.
    
    Args:
        product_id: The product ID to update
        request: Product update data (partial update allowed)
        current_user: Current authenticated user (must be ADMIN)
        db: Database session
        
    Returns:
        ProductResponse with updated product details
        
    Raises:
        HTTPException 404: If product not found
        HTTPException 400: If new name conflicts with existing product
        HTTPException 403: If user is not ADMIN
    """
    # Find product
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID {product_id} not found"
        )
    
    # Check for name conflict
    if request.name and request.name != product.name:
        existing = db.query(Product).filter(
            Product.name == request.name,
            Product.id != product_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Product with name '{request.name}' already exists"
            )
    
    # Validate quantity
    if request.quantity is not None and request.quantity < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Quantity cannot be negative"
        )
    
    # Update fields only if provided
    if request.name is not None:
        product.name = request.name
    if request.description is not None:
        product.description = request.description
    if request.quantity is not None:
        product.quantity = request.quantity
    
    # Save changes
    db.commit()
    db.refresh(product)
    
    return product


@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    Delete a product.
    Only ADMIN users can delete products.
    
    Args:
        product_id: The product ID to delete
        current_user: Current authenticated user (must be ADMIN)
        db: Database session
        
    Raises:
        HTTPException 404: If product not found
        HTTPException 403: If user is not ADMIN
    """
    # Find product
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID {product_id} not found"
        )
    
    # Delete product and related stock logs
    db.delete(product)
    db.commit()
    
    return None
