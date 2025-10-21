"""
Analytics service for reporting and insights.
"""
from datetime import datetime, timedelta
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from models import Sale, SaleProduct, Product, Account
from schemas import AnalyticsResponse


class AnalyticsService:
    """Service for analytics and reporting."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_sales_analytics(self, days: int = 30) -> AnalyticsResponse:
        """Get sales analytics for the specified number of days."""
        start_date = datetime.now() - timedelta(days=days)
        
        # Total sales and transactions
        sales_stats = self.db.query(
            func.sum(Sale.total).label('total_sales'),
            func.count(Sale.id).label('total_transactions')
        ).filter(
            Sale.timestamp >= start_date
        ).first()
        
        total_sales = float(sales_stats.total_sales or 0)
        total_transactions = int(sales_stats.total_transactions or 0)
        
        # Top products by quantity sold
        top_products = self.db.query(
            Product.ean_number,
            Product.product_name,
            func.sum(SaleProduct.quantity).label('total_quantity'),
            func.sum(SaleProduct.price_per_unit * SaleProduct.quantity).label('total_revenue')
        ).join(
            SaleProduct, Product.product_name == SaleProduct.product_name
        ).join(
            Sale, SaleProduct.sale_id == Sale.id
        ).filter(
            Sale.timestamp >= start_date
        ).group_by(
            Product.ean_number, Product.product_name
        ).order_by(
            desc('total_quantity')
        ).limit(10).all()
        
        top_products_list = []
        for product in top_products:
            top_products_list.append({
                "barcode": product.ean_number,
                "name": product.product_name,
                "quantity_sold": int(product.total_quantity),
                "revenue": float(product.total_revenue)
            })
        
        # Sales by date
        sales_by_date = self.db.query(
            func.date(Sale.timestamp).label('date'),
            func.sum(Sale.total_amount).label('daily_sales'),
            func.count(Sale.id).label('daily_transactions')
        ).filter(
            Sale.timestamp >= start_date
        ).group_by(
            func.date(Sale.timestamp)
        ).order_by(
            func.date(Sale.timestamp)
        ).all()
        
        sales_by_date_list = []
        for daily_sales in sales_by_date:
            sales_by_date_list.append({
                "date": daily_sales.date.isoformat(),
                "sales": float(daily_sales.daily_sales or 0),
                "transactions": int(daily_sales.daily_transactions or 0)
            })
        
        return AnalyticsResponse(
            total_sales=total_sales,
            total_transactions=total_transactions,
            top_products=top_products_list,
            sales_by_date=sales_by_date_list
        )
    
    def get_inventory_analytics(self) -> Dict[str, Any]:
        """Get inventory analytics."""
        # Low stock products (stock < 10)
        low_stock_products = self.db.query(Product).filter(
            Product.stock < 10
        ).all()
        
        low_stock_list = []
        for product in low_stock_products:
            low_stock_list.append({
                "barcode": product.barcode,
                "name": product.name,
                "stock": product.stock,
                "price": product.price
            })
        
        # Total inventory value
        total_inventory_value = self.db.query(
            func.sum(Product.stock * Product.price)
        ).scalar() or 0
        
        # Product count by source
        source_stats = self.db.query(
            Product.source,
            func.count(Product.barcode).label('count')
        ).group_by(Product.source).all()
        
        source_breakdown = {}
        for stat in source_stats:
            source_breakdown[stat.source] = int(stat.count)
        
        return {
            "low_stock_products": low_stock_list,
            "total_inventory_value": float(total_inventory_value),
            "source_breakdown": source_breakdown,
            "total_products": sum(source_breakdown.values())
        }
    
    def get_account_analytics(self) -> Dict[str, Any]:
        """Get account analytics."""
        # Account statistics
        account_stats = self.db.query(
            Account.role,
            func.count(Account.id).label('count'),
            func.sum(Account.balance).label('total_balance')
        ).group_by(Account.role).all()
        
        role_breakdown = {}
        total_balance = 0
        
        for stat in account_stats:
            role_breakdown[stat.role] = {
                "count": int(stat.count),
                "total_balance": float(stat.total_balance or 0)
            }
            total_balance += float(stat.total_balance or 0)
        
        return {
            "role_breakdown": role_breakdown,
            "total_accounts": sum(role["count"] for role in role_breakdown.values()),
            "total_balance": total_balance
        }
    
    def get_device_analytics(self) -> Dict[str, Any]:
        """Get device analytics."""
        from models import Device, QueuedAction
        
        # Device statistics
        device_count = self.db.query(Device).count()
        
        # Sync statistics
        sync_stats = self.db.query(
            QueuedAction.status,
            func.count(QueuedAction.id).label('count')
        ).group_by(QueuedAction.status).all()
        
        sync_breakdown = {}
        for stat in sync_stats:
            sync_breakdown[stat.status] = int(stat.count)
        
        # Recent sync activity
        recent_syncs = self.db.query(QueuedAction).filter(
            QueuedAction.created_at >= datetime.now() - timedelta(hours=24)
        ).count()
        
        return {
            "total_devices": device_count,
            "sync_breakdown": sync_breakdown,
            "recent_syncs_24h": recent_syncs
        }
