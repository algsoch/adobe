"""
AUDIT LOGGER - Enterprise-grade compliance logging
"""
import json
from datetime import datetime
from typing import Optional, Dict, Any
from pathlib import Path
import uuid

from config import settings


class AuditLogger:
    def __init__(self):
        self.audit_dir = settings.AUDIT_DIR
        
    async def log_compliance_check(
        self,
        request_id: str,
        user_id: str,
        brand_id: str,
        design_id: str,
        compliance_score: int,
        status: str,
        violations_count: int,
        additional_data: Optional[Dict] = None
    ) -> str:
        """
        Log a compliance check to disk
        Returns audit log ID
        """
        
        audit_log_id = f"audit_{uuid.uuid4().hex}"
        
        log_entry = {
            "audit_log_id": audit_log_id,
            "request_id": request_id,
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id,
            "brand_id": brand_id,
            "design_id": design_id,
            "compliance_score": compliance_score,
            "status": status,
            "violations_count": violations_count,
            "additional_data": additional_data or {}
        }
        
        # Write to daily log file
        log_date = datetime.utcnow().strftime("%Y-%m-%d")
        log_file = self.audit_dir / f"compliance_{log_date}.jsonl"
        
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
        
        return audit_log_id
    
    async def get_log(self, request_id: str) -> Optional[Dict]:
        """Retrieve audit log by request ID"""
        
        # Search through log files (last 7 days)
        for log_file in sorted(self.audit_dir.glob("compliance_*.jsonl"), reverse=True)[:7]:
            with open(log_file, 'r') as f:
                for line in f:
                    entry = json.loads(line)
                    if entry.get("request_id") == request_id:
                        return entry
        
        return None
    
    async def get_user_history(self, user_id: str, limit: int = 50) -> list:
        """Get compliance check history for a user"""
        
        history = []
        
        for log_file in sorted(self.audit_dir.glob("compliance_*.jsonl"), reverse=True)[:30]:
            with open(log_file, 'r') as f:
                for line in f:
                    entry = json.loads(line)
                    if entry.get("user_id") == user_id:
                        history.append(entry)
                        if len(history) >= limit:
                            return history
        
        return history
