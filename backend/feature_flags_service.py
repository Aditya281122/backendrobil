"""
Feature flags service for remote app control.
"""
from datetime import datetime
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from models import FeatureFlag
from schemas import FeatureFlagSchema, FeatureFlagsResponse


class FeatureFlagsService:
    """Service for managing feature flags."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all_flags(self) -> FeatureFlagsResponse:
        """Get all feature flags."""
        flags = self.db.query(FeatureFlag).all()
        
        flags_dict = {}
        for flag in flags:
            flags_dict[flag.name] = FeatureFlagSchema(
                name=flag.name,
                enabled=flag.enabled,
                min_version=flag.min_version,
                description=flag.description
            )
        
        return FeatureFlagsResponse(
            flags=flags_dict,
            last_updated=datetime.now()
        )
    
    def get_flag(self, name: str) -> Optional[FeatureFlagSchema]:
        """Get a specific feature flag."""
        flag = self.db.query(FeatureFlag).filter(FeatureFlag.name == name).first()
        
        if not flag:
            return None
        
        return FeatureFlagSchema(
            name=flag.name,
            enabled=flag.enabled,
            min_version=flag.min_version,
            description=flag.description
        )
    
    def create_or_update_flag(self, name: str, enabled: bool, 
                            min_version: str = None, description: str = None) -> FeatureFlagSchema:
        """Create or update a feature flag."""
        flag = self.db.query(FeatureFlag).filter(FeatureFlag.name == name).first()
        
        if flag:
            # Update existing flag
            flag.enabled = enabled
            flag.min_version = min_version
            flag.description = description
            flag.updated_at = datetime.now()
        else:
            # Create new flag
            flag = FeatureFlag(
                name=name,
                enabled=enabled,
                min_version=min_version,
                description=description
            )
            self.db.add(flag)
        
        self.db.commit()
        
        return FeatureFlagSchema(
            name=flag.name,
            enabled=flag.enabled,
            min_version=flag.min_version,
            description=flag.description
        )
    
    def delete_flag(self, name: str) -> bool:
        """Delete a feature flag."""
        flag = self.db.query(FeatureFlag).filter(FeatureFlag.name == name).first()
        
        if not flag:
            return False
        
        self.db.delete(flag)
        self.db.commit()
        
        return True
    
    def get_flags_for_device(self, app_version: str) -> Dict[str, Any]:
        """Get feature flags filtered by app version."""
        flags = self.db.query(FeatureFlag).filter(
            FeatureFlag.enabled == True
        ).all()
        
        filtered_flags = {}
        for flag in flags:
            # Check if app version meets minimum requirement
            if flag.min_version and self._compare_versions(app_version, flag.min_version) < 0:
                continue
            
            filtered_flags[flag.name] = {
                "enabled": flag.enabled,
                "min_version": flag.min_version,
                "description": flag.description
            }
        
        return filtered_flags
    
    def _compare_versions(self, version1: str, version2: str) -> int:
        """Compare two version strings. Returns -1 if version1 < version2, 0 if equal, 1 if version1 > version2."""
        def version_tuple(v):
            return tuple(map(int, v.split('.')))
        
        try:
            v1_tuple = version_tuple(version1)
            v2_tuple = version_tuple(version2)
            
            if v1_tuple < v2_tuple:
                return -1
            elif v1_tuple > v2_tuple:
                return 1
            else:
                return 0
        except ValueError:
            # If version parsing fails, treat as equal
            return 0
