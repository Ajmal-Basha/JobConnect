
"""
JobConnect - Audit Logs Models

Exports all SQLAlchemy models belonging to the Audit Logs module.
"""

from app.modules.audit_logs.models.audit_log import AuditLog

__all__ = [
    "AuditLog",
]
