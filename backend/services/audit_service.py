from flask import request
from backend.models import db, AuditLog


def log_action(admin_user, action_type, entity_name, description, entity_id=None):
    """
    Records an administrative action in the audit log for compliance and security tracking.
    """
    try:
        admin_id = admin_user.id if admin_user else None
        ip_addr = request.remote_addr if request else '127.0.0.1'
        
        log_entry = AuditLog(
            admin_id=admin_id,
            action_type=action_type,
            entity_name=entity_name,
            entity_id=str(entity_id) if entity_id is not None else None,
            description=description,
            ip_address=ip_addr
        )
        db.session.add(log_entry)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Error recording audit log: {e}")
