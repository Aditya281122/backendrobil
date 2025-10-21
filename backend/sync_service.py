"""
Sync service for handling device synchronization.
"""
import uuid
from datetime import datetime
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from models import Sale, SaleProduct, Account, Product, QueuedAction
from schemas import SyncActionResponse, SyncBatchResponse


class SyncService:
    """Service for handling device synchronization."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def process_sync_batch(self, device_id: str, actions: List[Dict[str, Any]]) -> SyncBatchResponse:
        """Process a batch of sync actions from a device."""
        responses = []
        processed_count = 0
        failed_count = 0
        
        for action in actions:
            try:
                response = self._process_single_action(device_id, action)
                responses.append(response)
                
                if response.status == "processed":
                    processed_count += 1
                else:
                    failed_count += 1
                    
            except Exception as e:
                # Handle unexpected errors
                response = SyncActionResponse(
                    client_id=action.get("client_id", "unknown"),
                    status="failed",
                    error_message=str(e)
                )
                responses.append(response)
                failed_count += 1
        
        return SyncBatchResponse(
            processed_count=processed_count,
            failed_count=failed_count,
            actions=responses
        )
    
    def _process_single_action(self, device_id: str, action: Dict[str, Any]) -> SyncActionResponse:
        """Process a single sync action."""
        client_id = action.get("client_id")
        action_type = action.get("type")
        payload = action.get("payload", {})
        
        if not client_id or not action_type:
            return SyncActionResponse(
                client_id=client_id or "unknown",
                status="failed",
                error_message="Missing client_id or type"
            )
        
        # Check if action already processed (idempotency)
        existing_action = self.db.query(QueuedAction).filter(
            QueuedAction.client_id == client_id
        ).first()
        
        if existing_action and existing_action.status == "processed":
            return SyncActionResponse(
                client_id=client_id,
                server_id=str(existing_action.id),
                status="duplicate"
            )
        
        try:
            if action_type == "sale":
                return self._process_sale_action(device_id, client_id, payload)
            elif action_type == "inventory":
                return self._process_inventory_action(device_id, client_id, payload)
            elif action_type == "account":
                return self._process_account_action(device_id, client_id, payload)
            else:
                return SyncActionResponse(
                    client_id=client_id,
                    status="failed",
                    error_message=f"Unknown action type: {action_type}"
                )
                
        except Exception as e:
            # Log the error and mark as failed
            self._log_failed_action(client_id, device_id, action_type, payload, str(e))
            return SyncActionResponse(
                client_id=client_id,
                status="failed",
                error_message=str(e)
            )
    
    def _process_sale_action(self, device_id: str, client_id: str, payload: Dict[str, Any]) -> SyncActionResponse:
        """Process a sale action - matches Vyapaars Android app structure."""
        # Create sale record
        sale = Sale(
            local_id=payload.get("local_id"),
            client_id=client_id,
            device_id=device_id,
            total_amount=payload.get("total_amount", 0.0),  # Matches Android app
            timestamp=datetime.fromisoformat(payload.get("timestamp", datetime.now().isoformat())),
            synced=True
        )
        
        self.db.add(sale)
        self.db.flush()  # Get the sale ID
        
        # Create sale products
        for item_data in payload.get("items", []):
            sale_product = SaleProduct(
                sale_id=sale.id,
                product_name=item_data.get("product_name"),  # Matches Android app
                quantity=item_data.get("quantity", 0),
                price_per_unit=item_data.get("price_per_unit", 0.0)  # Matches Android app
            )
            self.db.add(sale_product)
        
        # Update inventory
        self._update_inventory_for_sale(payload.get("items", []))
        
        # Mark action as processed
        self._mark_action_processed(client_id, device_id, "sale", payload, str(sale.id))
        
        self.db.commit()
        
        return SyncActionResponse(
            client_id=client_id,
            server_id=str(sale.id),
            status="processed"
        )
    
    def _process_inventory_action(self, device_id: str, client_id: str, payload: Dict[str, Any]) -> SyncActionResponse:
        """Process an inventory update action - matches Vyapaars Android app structure."""
        ean_number = payload.get("ean_number")  # Matches Android app
        quantity_change = payload.get("quantity_change", 0)
        
        if not ean_number:
            return SyncActionResponse(
                client_id=client_id,
                status="failed",
                error_message="Missing EAN number"
            )
        
        # Update product stock
        product = self.db.query(Product).filter(Product.ean_number == ean_number).first()
        if product:
            product.quantity += quantity_change  # Matches Android app
            product.last_updated_at = datetime.now()
            product.source = "local"  # Mark as locally modified
        
        # Mark action as processed
        self._mark_action_processed(client_id, device_id, "inventory", payload)
        
        self.db.commit()
        
        return SyncActionResponse(
            client_id=client_id,
            status="processed"
        )
    
    def _process_account_action(self, device_id: str, client_id: str, payload: Dict[str, Any]) -> SyncActionResponse:
        """Process an account update action."""
        # Create or update account
        account = Account(
            name=payload.get("name"),
            phone=payload.get("phone"),
            role=payload.get("role", "customer"),
            balance=payload.get("balance", 0.0),
            last_updated_at=datetime.now()
        )
        
        # Check if account exists by phone
        existing_account = self.db.query(Account).filter(
            Account.phone == account.phone
        ).first()
        
        if existing_account:
            existing_account.name = account.name
            existing_account.role = account.role
            existing_account.balance = account.balance
            existing_account.last_updated_at = datetime.now()
            account = existing_account
        else:
            self.db.add(account)
        
        # Mark action as processed
        self._mark_action_processed(client_id, device_id, "account", payload, str(account.id))
        
        self.db.commit()
        
        return SyncActionResponse(
            client_id=client_id,
            server_id=str(account.id),
            status="processed"
        )
    
    def _update_inventory_for_sale(self, items: List[Dict[str, Any]]):
        """Update inventory based on sale items - matches Vyapaars Android app structure."""
        for item in items:
            product_name = item.get("product_name")  # Matches Android app
            quantity = item.get("quantity", 0)
            
            if product_name and quantity > 0:
                # Find product by name (as used in Android app)
                product = self.db.query(Product).filter(Product.product_name == product_name).first()
                if product:
                    product.quantity -= quantity  # Matches Android app
                    product.last_updated_at = datetime.now()
                    product.source = "local"
    
    def _mark_action_processed(self, client_id: str, device_id: str, action_type: str, 
                             payload: Dict[str, Any], server_id: str = None):
        """Mark an action as processed in the queue."""
        queued_action = QueuedAction(
            client_id=client_id,
            device_id=device_id,
            action_type=action_type,
            payload=payload,
            status="processed",
            processed_at=datetime.now()
        )
        self.db.add(queued_action)
    
    def _log_failed_action(self, client_id: str, device_id: str, action_type: str, 
                          payload: Dict[str, Any], error_message: str):
        """Log a failed action."""
        queued_action = QueuedAction(
            client_id=client_id,
            device_id=device_id,
            action_type=action_type,
            payload=payload,
            status="failed",
            error_message=error_message,
            attempt_count=1
        )
        self.db.add(queued_action)
        self.db.commit()
