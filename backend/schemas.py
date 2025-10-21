"""
Pydantic schemas for API request/response validation.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class ActionType(str, Enum):
    SALE = "sale"
    INVENTORY = "inventory"
    ACCOUNT = "account"


class SyncBatchRequest(BaseModel):
    """Request schema for batch sync from device."""
    device_id: str
    app_version: str
    client_actions: List[Dict[str, Any]]


class SyncActionResponse(BaseModel):
    """Response for individual sync action."""
    client_id: str
    server_id: Optional[str] = None
    status: str  # "processed", "duplicate", "failed"
    error_message: Optional[str] = None
    corrections: Optional[Dict[str, Any]] = None


class SyncBatchResponse(BaseModel):
    """Response for batch sync."""
    processed_count: int
    failed_count: int
    actions: List[SyncActionResponse]


class ProductSchema(BaseModel):
    """Product data schema - matches Vyapaars Android app structure."""
    id: Optional[int] = None
    product_name: str
    ean_number: str
    brand_name: Optional[str] = None
    selling_price: float
    buying_price: float = 0.0
    quantity: int = 0
    size: Optional[str] = None
    image_url: Optional[str] = None
    source: str = "imported"

    class Config:
        from_attributes = True


class SaleProductSchema(BaseModel):
    """Sale product schema - matches Vyapaars Android app structure."""
    product_name: str
    quantity: int
    price_per_unit: float

    class Config:
        from_attributes = True


class SaleSchema(BaseModel):
    """Sale transaction schema - matches Vyapaars Android app structure."""
    id: Optional[int] = None
    local_id: str
    client_id: str
    total_amount: float
    timestamp: datetime
    items: List[SaleProductSchema]

    class Config:
        from_attributes = True


class AccountSchema(BaseModel):
    """Account schema."""
    name: str
    phone: str
    role: str
    balance: float = 0.0

    class Config:
        from_attributes = True


class CSVMetaResponse(BaseModel):
    """CSV metadata response."""
    version: str
    checksum: str
    size: int
    last_modified: float
    min_app_version: Optional[str] = None
    notes: Optional[str] = None


class FeatureFlagSchema(BaseModel):
    """Feature flag schema."""
    name: str
    enabled: bool
    min_version: Optional[str] = None
    description: Optional[str] = None

    class Config:
        from_attributes = True


class FeatureFlagsResponse(BaseModel):
    """Feature flags response."""
    flags: Dict[str, FeatureFlagSchema]
    last_updated: datetime


class InventoryUpdateSchema(BaseModel):
    """Inventory update schema."""
    barcode: str
    quantity_change: int
    reason: str = "sale"


class AnalyticsResponse(BaseModel):
    """Analytics data response."""
    total_sales: float
    total_transactions: int
    top_products: List[Dict[str, Any]]
    sales_by_date: List[Dict[str, Any]]


class DeviceRegistrationSchema(BaseModel):
    """Device registration schema."""
    device_id: str
    device_name: Optional[str] = None
    app_version: str


class ErrorResponse(BaseModel):
    """Error response schema."""
    error: str
    detail: Optional[str] = None
    code: Optional[str] = None
