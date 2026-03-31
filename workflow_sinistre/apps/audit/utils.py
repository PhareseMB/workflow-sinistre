import logging
from typing import Optional, Any

logger = logging.getLogger('apps.audit')


def log_action(
    user,
    action: str,
    model: str,
    old_value: Optional[Any] = None,
    new_value: Optional[Any] = None,
    ip_address: Optional[str] = None,
    object_id: str = '',
    extra: Optional[Any] = None,
):
    from .models import AuditLog
    try:
        AuditLog.objects.create(
            utilisateur=user if user and user.is_authenticated else None,
            username_snapshot=user.username if user and user.is_authenticated else 'anonymous',
            action=action,
            modele_concerne=model,
            object_id=str(object_id),
            ancienne_valeur=old_value,
            nouvelle_valeur=new_value,
            adresse_ip=ip_address,
            extra=extra,
        )
    except Exception as e:
        logger.error(f"Erreur lors de l'enregistrement de l'audit log: {e}")
