"""
CSV service for handling product data uploads and downloads.
"""
import os
import hashlib
import pandas as pd
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from models import Product, CSVVersion
from schemas import CSVMetaResponse


class CSVService:
    """Service for handling CSV operations."""
    
    def __init__(self, db: Session):
        self.db = db
        self.assets_dir = os.path.join(os.path.dirname(__file__), "assets")
        self.versions_dir = os.path.join(self.assets_dir, "versions")
        
        # Ensure directories exist
        os.makedirs(self.assets_dir, exist_ok=True)
        os.makedirs(self.versions_dir, exist_ok=True)
    
    def upload_products_csv(self, file_content: bytes, filename: str, 
                          min_app_version: Optional[str] = None, 
                          notes: Optional[str] = None) -> Dict[str, Any]:
        """Upload and process a new products CSV file."""
        try:
            # Validate CSV content
            df = self._validate_csv_content(file_content)
            
            # Generate version info
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            versioned_filename = f"products_{timestamp}.csv"
            versioned_path = os.path.join(self.versions_dir, versioned_filename)
            
            # Save versioned file
            with open(versioned_path, "wb") as f:
                f.write(file_content)
            
            # Calculate checksum
            checksum = hashlib.sha256(file_content).hexdigest()
            file_size = len(file_content)
            
            # Update main products.csv
            main_path = os.path.join(self.assets_dir, "products.csv")
            with open(main_path, "wb") as f:
                f.write(file_content)
            
            # Record version in database
            csv_version = CSVVersion(
                filename=versioned_filename,
                version=timestamp,
                checksum=checksum,
                size=file_size,
                min_app_version=min_app_version,
                notes=notes
            )
            self.db.add(csv_version)
            
            # Deactivate previous versions
            self.db.query(CSVVersion).filter(
                CSVVersion.filename != versioned_filename
            ).update({"is_active": False})
            
            self.db.commit()
            
            return {
                "message": f"Successfully uploaded and versioned as {versioned_filename}",
                "version": timestamp,
                "checksum": checksum,
                "size": file_size
            }
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to process CSV: {str(e)}")
    
    def get_csv_meta(self) -> CSVMetaResponse:
        """Get metadata for the latest CSV file."""
        latest_version = self.db.query(CSVVersion).filter(
            CSVVersion.is_active == True
        ).order_by(CSVVersion.created_at.desc()).first()
        
        if not latest_version:
            # Fallback to main products.csv
            main_path = os.path.join(self.assets_dir, "products.csv")
            if not os.path.exists(main_path):
                raise Exception("No products CSV found")
            
            with open(main_path, "rb") as f:
                content = f.read()
                checksum = hashlib.sha256(content).hexdigest()
                file_stat = os.stat(main_path)
            
            return CSVMetaResponse(
                version="base",
                checksum=checksum,
                size=file_stat.st_size,
                last_modified=file_stat.st_mtime
            )
        
        # Get file stats
        versioned_path = os.path.join(self.versions_dir, latest_version.filename)
        if os.path.exists(versioned_path):
            file_stat = os.stat(versioned_path)
            return CSVMetaResponse(
                version=latest_version.version,
                checksum=latest_version.checksum,
                size=latest_version.size,
                last_modified=file_stat.st_mtime,
                min_app_version=latest_version.min_app_version,
                notes=latest_version.notes
            )
        else:
            raise Exception("CSV file not found")
    
    def get_latest_csv_path(self) -> str:
        """Get the path to the latest CSV file."""
        latest_version = self.db.query(CSVVersion).filter(
            CSVVersion.is_active == True
        ).order_by(CSVVersion.created_at.desc()).first()
        
        if latest_version:
            versioned_path = os.path.join(self.versions_dir, latest_version.filename)
            if os.path.exists(versioned_path):
                return versioned_path
        
        # Fallback to main products.csv
        main_path = os.path.join(self.assets_dir, "products.csv")
        if os.path.exists(main_path):
            return main_path
        
        raise Exception("No products CSV found")
    
    def _validate_csv_content(self, content: bytes) -> pd.DataFrame:
        """Validate CSV content and return as DataFrame - works with your original CSV format."""
        try:
            # Try to read as CSV
            df = pd.read_csv(io.StringIO(content.decode('utf-8')))
            
            # Validate required columns for your original format
            # Expected format: barcode, name, brand, price, image_url, stock
            required_columns = ['barcode', 'name', 'price']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                raise ValueError(f"Missing required columns: {missing_columns}")
            
            # Validate data types
            if not pd.api.types.is_numeric_dtype(df['price']):
                raise ValueError("Price column must be numeric")
            
            # Check for duplicate barcodes
            if df['barcode'].duplicated().any():
                raise ValueError("Duplicate barcodes found in CSV")
            
            # Validate barcode format (basic check)
            if df['barcode'].isna().any():
                raise ValueError("Barcode cannot be empty")
            
            return df
            
        except Exception as e:
            raise ValueError(f"Invalid CSV format: {str(e)}")
    
    def import_csv_to_database(self, csv_path: str) -> Dict[str, Any]:
        """Import CSV data into the database - works with your original CSV format."""
        try:
            df = pd.read_csv(csv_path)
            
            imported_count = 0
            updated_count = 0
            
            for _, row in df.iterrows():
                # Check if product exists by barcode
                existing_product = self.db.query(Product).filter(
                    Product.ean_number == row['barcode']  # Use barcode as EAN number
                ).first()
                
                if existing_product:
                    # Update existing product (metadata only, not stock)
                    existing_product.product_name = row['name']
                    existing_product.brand_name = row.get('brand', existing_product.brand_name)
                    existing_product.selling_price = float(row['price'])
                    existing_product.image_url = row.get('image_url', existing_product.image_url)
                    existing_product.source = "imported"
                    existing_product.updated_at = datetime.now()
                    updated_count += 1
                else:
                    # Create new product
                    new_product = Product(
                        product_name=row['name'],
                        ean_number=row['barcode'],  # Use barcode as EAN number
                        brand_name=row.get('brand'),
                        selling_price=float(row['price']),
                        buying_price=0.0,  # Default buying price
                        quantity=int(row.get('stock', 0)),  # Use stock as initial quantity
                        size="",  # Not in your original format
                        image_url=row.get('image_url'),
                        source="imported"
                    )
                    self.db.add(new_product)
                    imported_count += 1
            
            self.db.commit()
            
            return {
                "imported": imported_count,
                "updated": updated_count,
                "total": len(df)
            }
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to import CSV to database: {str(e)}")


# Import io module for CSV validation
import io
