"""
Pydantic schemas for product inventory management.
Used for request/response validation in CRUD operations.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ProductCreateRequest(BaseModel):
    """Schema for creating a new product."""
    name: str = Field(..., min_length=1, max_length=255, description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    quantity: int = Field(default=0, ge=0, description="Initial quantity (must be >= 0)")
    
    class Config:
        examples = {
            "example": {
                "name": "Laptop",
                "description": "High-performance laptop",
                "quantity": 10
            }
        }


class ProductUpdateRequest(BaseModel):
    """Schema for updating a product."""
    name: Optional[str] = Field(None, min_length=1, max_length=255, description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    quantity: Optional[int] = Field(None, ge=0, description="Quantity (must be >= 0)")
    
    class Config:
        examples = {
            "example": {
                "name": "Laptop Pro",
                "description": "Updated description",
                "quantity": 15
            }
        }


class ProductResponse(BaseModel):
    """Response schema for product data."""
    id: int = Field(..., description="Product ID")
    name: str = Field(..., description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    quantity: int = Field(..., description="Current quantity in stock")
    created_by: int = Field(..., description="User ID who created this product")
    created_at: datetime = Field(..., description="When product was created")
    
    class Config:
        from_attributes = True
        examples = {
            "example": {
                "id": 1,
                "name": "Laptop",
                "description": "High-performance laptop",
                "quantity": 10,
                "created_by": 1,
                "created_at": "2026-02-19T10:30:00"
            }
        }


class ProductDetailResponse(ProductResponse):
    """Extended response with creator username."""
    created_by_username: Optional[str] = Field(None, description="Username of creator")
    
    class Config:
        from_attributes = True


class ProductListResponse(BaseModel):
    """Response schema for paginated product list."""
    items: list[ProductResponse] = Field(..., description="List of products")
    total: int = Field(..., description="Total count of products")
    skip: int = Field(..., description="Number of skipped items")
    limit: int = Field(..., description="Limit of items per page")
    
    class Config:
        examples = {
            "example": {
                "items": [
                    {
                        "id": 1,
                        "name": "Laptop",
                        "description": "High-performance laptop",
                        "quantity": 10,
                        "created_by": 1,
                        "created_at": "2026-02-19T10:30:00"
                    }
                ],
                "total": 1,
                "skip": 0,
                "limit": 10
            }
        }
