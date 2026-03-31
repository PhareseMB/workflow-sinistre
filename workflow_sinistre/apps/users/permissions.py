from rest_framework.permissions import BasePermission


class IsITAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'it_admin'


class IsAdminOrITAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ('admin', 'it_admin')


class IsArchiveAgent(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ('archive', 'admin', 'it_admin')


class IsRedacteur(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ('redacteur', 'admin', 'it_admin')


class ReadOnly(BasePermission):
    def has_permission(self, request, view):
        return request.method in ('GET', 'HEAD', 'OPTIONS')
