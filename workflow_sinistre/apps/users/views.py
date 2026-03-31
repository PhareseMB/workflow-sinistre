import logging
from django.utils import timezone
from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import User, LoginHistory
from .serializers import (
    UserSerializer, UserCreateSerializer, UserUpdateSerializer,
    ChangePasswordSerializer, LoginSerializer, LoginHistorySerializer
)
from .permissions import IsITAdmin, IsAdminOrITAdmin
from apps.audit.services import AuditService

logger = logging.getLogger('apps.users')


def get_client_ip(request):
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    return x_forwarded.split(',')[0] if x_forwarded else request.META.get('REMOTE_ADDR')


class LoginView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        ip = get_client_ip(request)
        if not serializer.is_valid():
            username = request.data.get('username', '')
            try:
                user = User.objects.get(username=username)
                LoginHistory.objects.create(
                    user=user, ip_address=ip, success=False,
                    user_agent=request.META.get('HTTP_USER_AGENT', ''))
            except User.DoesNotExist:
                pass
            return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)

        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])
        LoginHistory.objects.create(
            user=user, ip_address=ip, success=True,
            user_agent=request.META.get('HTTP_USER_AGENT', ''))
        AuditService.log(user=user, action='LOGIN', model='User', ip_address=ip)
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': UserSerializer(user).data,
        })


class LogoutView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            AuditService.log(
                user=request.user, action='LOGOUT', model='User',
                ip_address=get_client_ip(request))
            return Response({'message': 'Déconnexion réussie.'})
        except TokenError:
            # Token déjà expiré ou invalide — on déconnecte quand même
            return Response({'message': 'Déconnexion réussie.'})
        except Exception as e:
            logger.error(f"Erreur logout: {e}")
            return Response({'message': 'Déconnexion réussie.'})


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by('-date_joined')
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['role', 'is_active']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    ordering_fields = ['date_joined', 'last_name']

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        if self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'me', 'change_password']:
            return [IsAuthenticated()]
        return [IsITAdmin()]

    def perform_create(self, serializer):
        user = serializer.save()
        AuditService.log(
            user=self.request.user, action='CREATE_USER', model='User',
            new_value={'username': user.username, 'role': user.role},
            ip_address=get_client_ip(self.request))

    def perform_update(self, serializer):
        old = UserSerializer(self.get_object()).data
        user = serializer.save()
        AuditService.log(
            user=self.request.user, action='UPDATE_USER', model='User',
            old_value=old, new_value=UserSerializer(user).data,
            ip_address=get_client_ip(self.request))

    @action(detail=False, methods=['get', 'patch'], permission_classes=[IsAuthenticated])
    def me(self, request):
        if request.method == 'GET':
            return Response(UserSerializer(request.user).data)
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def change_password(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            request.user.set_password(serializer.validated_data['new_password'])
            request.user.save()
            AuditService.log(
                user=request.user, action='CHANGE_PASSWORD', model='User',
                ip_address=get_client_ip(request))
            return Response({'message': 'Mot de passe modifié avec succès.'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'], permission_classes=[IsITAdmin])
    def reset_password(self, request, pk=None):
        user = self.get_object()
        new_password = request.data.get('new_password', 'Changeme123!')
        user.set_password(new_password)
        user.save()
        AuditService.log(
            user=request.user, action='RESET_PASSWORD', model='User',
            new_value={'target_user': user.username},
            ip_address=get_client_ip(request))
        return Response({'message': 'Mot de passe réinitialisé.'})

    @action(detail=True, methods=['post'], permission_classes=[IsITAdmin])
    def toggle_active(self, request, pk=None):
        user = self.get_object()
        user.is_active = not user.is_active
        user.save()
        action_name = 'ACTIVATE_USER' if user.is_active else 'DEACTIVATE_USER'
        AuditService.log(
            user=request.user, action=action_name, model='User',
            new_value={'target_user': user.username, 'is_active': user.is_active},
            ip_address=get_client_ip(request))
        return Response({
            'message': f'Utilisateur {"activé" if user.is_active else "désactivé"}.',
            'is_active': user.is_active
        })
