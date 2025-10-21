
"""
🚀 MAIN BACKEND SERVER - Vyapaars POS System

This is the main server that your Android app connects to.
It receives data from your app and stores it in a database.

WHAT THIS FILE DOES:
- Creates the main FastAPI server
- Defines all the API endpoints your app can use
- Handles device registration and authentication
- Processes data sync from your Android app
- Serves analytics and CSV files

ENDPOINTS YOUR APP USES:
- POST /api/v1/devices/register - Register your app
- POST /api/v1/sync/batch - Send data from your app
- GET /api/v1/analytics/* - View your data

TO START THE SERVER:
python start.py

TO TEST THE SERVER:
python test_connection.py
"""
import os
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, status
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import get_db, engine, Base
from models import Device
from schemas import (
    SyncBatchRequest, SyncBatchResponse, CSVMetaResponse, 
    FeatureFlagsResponse, AnalyticsResponse, DeviceRegistrationSchema,
    ErrorResponse
)
from sync_service import SyncService
from csv_service import CSVService
from feature_flags_service import FeatureFlagsService
from analytics_service import AnalyticsService
from auth import get_current_device, create_device_token
import structlog

# 📝 LOGGING SETUP - This helps us see what's happening
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# 🗄️ DATABASE SETUP - Creates tables for storing your app data
Base.metadata.create_all(bind=engine)

# 🚀 CREATE THE MAIN SERVER - This is your backend API
app = FastAPI(
    title="POS Backend API",
    description="Backend API for offline-first POS system",
    version="1.0.0"
)

# 🌐 CORS SETUP - Allows your Android app to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🏥 HEALTH CHECK - Test if backend is running
@app.get("/")
def read_root():
    """Health check endpoint - use this to test if backend is working."""
    return {"message": "POS Backend is running.", "timestamp": datetime.now().isoformat()}

# 📱 DEVICE REGISTRATION - Your Android app registers here first
@app.post("/api/v1/devices/register", response_model=dict)
async def register_device(device_data: DeviceRegistrationSchema, db: Session = Depends(get_db)):
    """Register a new device - your Android app calls this first to get a token."""
    try:
        # Check if device already exists
        existing_device = db.query(Device).filter(Device.device_id == device_data.device_id).first()
        
        if existing_device:
            # Update last seen
            existing_device.last_seen = datetime.now()
            existing_device.app_version = device_data.app_version
            if device_data.device_name:
                existing_device.device_name = device_data.device_name
        else:
            # Create new device
            device = Device(
                device_id=device_data.device_id,
                device_name=device_data.device_name,
                app_version=device_data.app_version
            )
            db.add(device)
        
        db.commit()
        
        # Create device token
        token = create_device_token(device_data.device_id)
        
        return {
            "message": "Device registered successfully",
            "device_id": device_data.device_id,
            "token": token
        }
        
    except Exception as e:
        logger.error("Device registration failed", error=str(e), device_id=device_data.device_id)
        raise HTTPException(status_code=500, detail="Device registration failed")

# 🔄 DATA SYNC - Your Android app sends data here
@app.post("/api/v1/sync/batch", response_model=SyncBatchResponse)
async def sync_batch(
    sync_request: SyncBatchRequest,
    db: Session = Depends(get_db),
    current_device: Device = Depends(get_current_device)
):
    """Process batch sync from device - your Android app sends sales, inventory, etc. here."""
    try:
        logger.info("Processing sync batch", device_id=current_device.device_id, action_count=len(sync_request.client_actions))
        
        sync_service = SyncService(db)
        response = sync_service.process_sync_batch(
            current_device.device_id, 
            sync_request.client_actions
        )
        
        logger.info("Sync batch completed", 
                   device_id=current_device.device_id,
                   processed=response.processed_count,
                   failed=response.failed_count)
        
        return response
        
    except Exception as e:
        logger.error("Sync batch failed", error=str(e), device_id=current_device.device_id)
        raise HTTPException(status_code=500, detail="Sync processing failed")

# CSV Asset Endpoints
@app.post("/api/v1/assets/products.csv")
async def upload_products_csv(
    file: UploadFile = File(...),
    min_app_version: str = None,
    notes: str = None,
    db: Session = Depends(get_db)
):
    """Upload a new products CSV file."""
    if file.content_type != "text/csv":
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload a CSV file.")

    try:
        content = await file.read()
        csv_service = CSVService(db)
        
        result = csv_service.upload_products_csv(
            content, 
            file.filename, 
            min_app_version, 
            notes
        )
        
        # Import CSV to database
        csv_path = csv_service.get_latest_csv_path()
        import_result = csv_service.import_csv_to_database(csv_path)
        
        logger.info("CSV uploaded and imported", 
                   version=result["version"],
                   imported=import_result["imported"],
                   updated=import_result["updated"])
        
        return {
            **result,
            "import_stats": import_result
        }
        
    except Exception as e:
        logger.error("CSV upload failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"CSV upload failed: {str(e)}")

@app.get("/api/v1/assets/products/meta", response_model=CSVMetaResponse)
async def get_products_meta(db: Session = Depends(get_db)):
    """Get metadata for the latest products CSV."""
    try:
        csv_service = CSVService(db)
        return csv_service.get_csv_meta()
    except Exception as e:
        logger.error("Failed to get CSV metadata", error=str(e))
        raise HTTPException(status_code=404, detail="CSV metadata not found")

@app.get("/api/v1/assets/products.csv")
async def download_products_csv(db: Session = Depends(get_db)):
    """Download the latest products CSV file."""
    try:
        csv_service = CSVService(db)
        csv_path = csv_service.get_latest_csv_path()
        
        return FileResponse(
            path=csv_path, 
            media_type="text/csv", 
            filename="products.csv"
        )
    except Exception as e:
        logger.error("CSV download failed", error=str(e))
        raise HTTPException(status_code=404, detail="CSV file not found")

# Feature Flags Endpoints
@app.get("/api/v1/config/flags", response_model=FeatureFlagsResponse)
async def get_feature_flags(
    app_version: str = None,
    db: Session = Depends(get_db)
):
    """Get feature flags for the app."""
    try:
        flags_service = FeatureFlagsService(db)
        
        if app_version:
            flags_dict = flags_service.get_flags_for_device(app_version)
            return FeatureFlagsResponse(
                flags=flags_dict,
                last_updated=datetime.now()
            )
        else:
            return flags_service.get_all_flags()
            
    except Exception as e:
        logger.error("Failed to get feature flags", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get feature flags")

@app.post("/api/v1/config/flags/{flag_name}")
async def create_or_update_flag(
    flag_name: str,
    enabled: bool,
    min_version: str = None,
    description: str = None,
    db: Session = Depends(get_db)
):
    """Create or update a feature flag."""
    try:
        flags_service = FeatureFlagsService(db)
        flag = flags_service.create_or_update_flag(flag_name, enabled, min_version, description)
        
        logger.info("Feature flag updated", flag_name=flag_name, enabled=enabled)
        return flag
        
    except Exception as e:
        logger.error("Failed to update feature flag", error=str(e), flag_name=flag_name)
        raise HTTPException(status_code=500, detail="Failed to update feature flag")

# 📊 ANALYTICS ENDPOINTS - View your app data here
@app.get("/api/v1/analytics/sales", response_model=AnalyticsResponse)
async def get_sales_analytics(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get sales analytics - see your sales data from the app."""
    try:
        analytics_service = AnalyticsService(db)
        return analytics_service.get_sales_analytics(days)
    except Exception as e:
        logger.error("Failed to get sales analytics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get sales analytics")

@app.get("/api/v1/analytics/inventory")
async def get_inventory_analytics(db: Session = Depends(get_db)):
    """Get inventory analytics."""
    try:
        analytics_service = AnalyticsService(db)
        return analytics_service.get_inventory_analytics()
    except Exception as e:
        logger.error("Failed to get inventory analytics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get inventory analytics")

@app.get("/api/v1/analytics/accounts")
async def get_account_analytics(db: Session = Depends(get_db)):
    """Get account analytics."""
    try:
        analytics_service = AnalyticsService(db)
        return analytics_service.get_account_analytics()
    except Exception as e:
        logger.error("Failed to get account analytics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get account analytics")

@app.get("/api/v1/analytics/devices")
async def get_device_analytics(db: Session = Depends(get_db)):
    """Get device analytics."""
    try:
        analytics_service = AnalyticsService(db)
        return analytics_service.get_device_analytics()
    except Exception as e:
        logger.error("Failed to get device analytics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get device analytics")

# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions with structured logging."""
    logger.error("HTTP exception", status_code=exc.status_code, detail=exc.detail)
    return {"error": exc.detail, "status_code": exc.status_code}

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error("Unhandled exception", error=str(exc))
    return {"error": "Internal server error", "status_code": 500}

