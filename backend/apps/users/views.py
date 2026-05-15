from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .idgen import next_institution_numeric_id
from .models import User
from .mail import send_activation_email
from .permissions import IsAdmin, IsAdminOrInstructor, IsAdminOrSelf
from .serializers import AdminCreateUserSerializer, AdminFullUserSerializer, UserSerializer


class UserViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.RetrieveModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    queryset = User.objects.all()

    def get_queryset(self):
        qs = User.objects.all()
        if self.action == "list" and self.request.user.role == "instructor":
            return qs.filter(role="student")
        return qs

    def get_serializer_class(self):
        user = self.request.user
        if self.action == "create":
            return AdminCreateUserSerializer
        if getattr(user, "is_authenticated", False) and getattr(user, "role", None) == "admin":
            return AdminFullUserSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action == "list":
            return [IsAdminOrInstructor()]
        if self.action == "create":
            return [IsAdmin()]
        if self.action in ("retrieve", "update", "partial_update"):
            return [IsAdminOrSelf()]
        if self.action == "next_reference_id":
            return [IsAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        user = serializer.save()
        send_activation_email(user)

    @action(detail=False, methods=["get"], permission_classes=[IsAdmin])
    def next_reference_id(self, request):
        return Response({"id": next_institution_numeric_id()})

    @action(detail=True, methods=["post"], permission_classes=[IsAdmin])
    def resend_activation(self, request, pk=None):
        user = self.get_object()
        if user.is_verified:
            return Response({"detail": "User is already verified."}, status=400)
        send_activation_email(user)
        return Response(status=204)
