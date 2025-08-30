"""
Web Dashboard Module

This module contains:
- Flask web application
- Socket.IO for real-time updates
- Dashboard templates and static files
"""

from .app import app, add_alert, update_status

__all__ = [
    'app',
    'add_alert',
    'update_status'
]
