import logging
from django.contrib.auth import authenticate
from django.utils import timezone
from .models import User, LoginHistory

logger = logging.getLogger('apps.users')


class UserService:
    @staticmethod
    def create_user(data: dict) -> User:
        user = User.objects.create_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            first_name=data.get('first_name', ''),
            last_name=data.get('last_name', ''),
            role=data.get('role', 'redacteur'),
            phone=data.get('phone', ''),
            department=data.get('department', ''),
        )
        logger.info(f"Utilisateur créé: {user.username} (role: {user.role})")
        return user

    @staticmethod
    def toggle_user_status(user: User) -> User:
        user.is_active = not user.is_active
        user.save(update_fields=['is_active'])
        action = "activé" if user.is_active else "désactivé"
        logger.info(f"Utilisateur {user.username} {action}")
        return user

    @staticmethod
    def reset_password(user: User, new_password: str) -> None:
        user.set_password(new_password)
        user.save(update_fields=['password'])
        logger.info(f"Mot de passe réinitialisé pour: {user.username}")

    @staticmethod
    def record_login(user: User, ip_address: str, user_agent: str, success: bool) -> LoginHistory:
        history = LoginHistory.objects.create(
            user=user,
            ip_address=ip_address,
            user_agent=user_agent,
            success=success,
        )
        if success:
            user.last_login_ip = ip_address
            user.save(update_fields=['last_login_ip'])
        return history

    @staticmethod
    def get_active_users_count() -> int:
        return User.objects.filter(is_active=True).count()
