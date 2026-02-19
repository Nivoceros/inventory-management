"""
SQLAlchemy ORM models for database tables.
Defines User, Product, and StockLog entities.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import enum as py_enum


# Create declarative base for ORM models
Base = declarative_base()


class RoleEnum(py_enum.Enum):
    """Enumeration for user roles."""
    ADMIN = "ADMIN"
    USER = "USER"


class User(Base):
    """
    User model representing system users.
    
    Attributes:
        id: Primary key, auto-incrementing integer
        username: Unique username for login (max 100 chars)
        email: Unique email address (max 255 chars)
        password_hash: Bcrypt hashed password
        role: User role - ADMIN or USER (default: USER)
        created_at: Timestamp when user was created
        products: Relationship to products created by this user
        stock_logs: Relationship to stock logs updated by this user
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="USER")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    products = relationship("Product", back_populates="created_by_user")
    stock_logs = relationship("StockLog", back_populates="updated_by_user")
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"


class Product(Base):
    """
    Product model representing inventory items.
    
    Attributes:
        id: Primary key, auto-incrementing integer
        name: Product name (max 255 chars, unique)
        description: Optional product description
        quantity: Current quantity in stock (minimum 0)
        created_by: Foreign key to User (who created this product)
        created_at: Timestamp when product was created
        created_by_user: Relationship to User who created it
        stock_logs: Relationship to all stock change logs for this product
    """
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    quantity = Column(Integer, default=0, nullable=False, index=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    created_by_user = relationship("User", back_populates="products")
    stock_logs = relationship("StockLog", back_populates="product")
    
    def __repr__(self):
        return f"<Product(id={self.id}, name='{self.name}', quantity={self.quantity})>"


class StockLog(Base):
    """
    StockLog model for audit trail of stock changes.
    Every stock increase/decrease is logged here.
    
    Attributes:
        id: Primary key, auto-incrementing integer
        product_id: Foreign key to Product
        change: The quantity change (positive for increase, negative for decrease)
        reason: Reason for the change (e.g., "Received shipment", "Sold to customer")
        updated_by: Foreign key to User (who made the change, must be ADMIN)
        timestamp: When the change was made
        product: Relationship to Product
        updated_by_user: Relationship to User who made the change
    """
    __tablename__ = "stock_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    change = Column(Integer, nullable=False)  # Can be positive or negative
    reason = Column(String(255), nullable=True)
    updated_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    product = relationship("Product", back_populates="stock_logs")
    updated_by_user = relationship("User", back_populates="stock_logs")
    
    def __repr__(self):
        return f"<StockLog(id={self.id}, product_id={self.product_id}, change={self.change})>"
