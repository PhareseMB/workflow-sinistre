from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'admin'


class IsITAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'it_admin'


class IsAdminOrITAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ['admin', 'it_admin']


class IsArchive(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ['archive', 'admin', 'it_admin']


class IsRedacteur(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ['redacteur', 'admin', 'it_admin']


class IsAuthenticatedAndActive(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_active
