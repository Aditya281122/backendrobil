"""
📋 DATABASE MODELS - Database Tables

This file defines the database tables where your app data is stored.
Each class represents a table in the database.

TABLES CREATED:
- Device: Stores your Android devices
- Product: Stores product information
- Sale: Stores sales transactions
- SaleProduct: Stores individual sale items
- Account: Stores customer accounts
- QueuedAction: Stores sync actions

DON'T TOUCH THIS FILE - It's automatically configured.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import uuid
from datetime import datetime


class Product(Base):
    """Product master data - matches Vyapaars Android app structure."""
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    product_name = Column(String, nullable=False)
    ean_number = Column(String, unique=True, index=True)  # Matches Android app
    brand_name = Column(String)
    selling_price = Column(Float, nullable=False)  # Matches Android app
    buying_price = Column(Float, default=0.0)  # Matches Android app
    quantity = Column(Integer, default=0)  # Matches Android app
    size = Column(String)  # Matches Android app
    image_url = Column(String)
    last_updated_at = Column(DateTime, default=func.now())
    source = Column(String, default="imported")  # "imported" or "local"
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


class Sale(Base):
    """Sales transactions - matches Vyapaars Android app structure."""
    __tablename__ = "sales"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    local_id = Column(String, unique=True, index=True)  # Device-generated UUID
    client_id = Column(String, unique=True, index=True)  # Idempotency key
    device_id = Column(String, index=True)
    total_amount = Column(Float, nullable=False)  # Matches Android app
    timestamp = Column(DateTime, default=func.now())  # Matches Android app
    synced = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    items = relationship("SaleProduct", back_populates="sale", cascade="all, delete-orphan")


class SaleProduct(Base):
    """Individual items within a sale - matches Vyapaars Android app structure."""
    __tablename__ = "sale_products"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    sale_id = Column(Integer, ForeignKey("sales.id"))
    product_name = Column(String, nullable=False)  # Matches Android app
    quantity = Column(Integer, nullable=False)  # Matches Android app
    price_per_unit = Column(Float, nullable=False)  # Matches Android app
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    sale = relationship("Sale", back_populates="items")


class Account(Base):
    """Customer/Vendor accounts."""
    __tablename__ = "accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    phone = Column(String, unique=True, index=True)
    role = Column(String, nullable=False)  # "customer" or "vendor"
    balance = Column(Float, default=0.0)
    last_updated_at = Column(DateTime, default=func.now())
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


class QueuedAction(Base):
    """Actions queued for sync from devices."""
    __tablename__ = "queued_actions"
    
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(String, unique=True, index=True)  # Idempotency key
    device_id = Column(String, index=True)
    action_type = Column(String, nullable=False)  # "sale", "inventory", "account"
    payload = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=func.now())
    processed_at = Column(DateTime)
    status = Column(String, default="pending")  # "pending", "processed", "failed"
    attempt_count = Column(Integer, default=0)
    error_message = Column(Text)


class Device(Base):
    """Registered devices."""
    __tablename__ = "devices"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String, unique=True, index=True)
    device_name = Column(String)
    app_version = Column(String)
    last_seen = Column(DateTime, default=func.now())
    created_at = Column(DateTime, default=func.now())


class FeatureFlag(Base):
    """Feature flags for remote app control."""
    __tablename__ = "feature_flags"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    enabled = Column(Boolean, default=False)
    min_version = Column(String)
    description = Column(Text)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


class CSVVersion(Base):
    """Track CSV file versions and metadata."""
    __tablename__ = "csv_versions"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    version = Column(String, nullable=False)
    checksum = Column(String, nullable=False)
    size = Column(Integer, nullable=False)
    min_app_version = Column(String)
    notes = Column(Text)
    created_at = Column(DateTime, default=func.now())
    is_active = Column(Boolean, default=True)
