import logging
from .models import AuditLog

logger = logging.getLogger("apps.audit")

class AuditService:
    @staticmethod
    def log(user=None, action="", model="", object_id="", old_value=None,
            new_value=None, ip_address=None, description=""):
        try:
            AuditLog.objects.create(
                user=user, action=action, model_concerne=model,
                object_id=str(object_id) if object_id else "",
                ancienne_valeur=old_value, nouvelle_valeur=new_value,
                adresse_ip=ip_address, description=description,
            )
        except Exception as e:
            logger.error(f"Erreur audit log: {e}")