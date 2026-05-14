from rest_framework import viewsets, mixins
from rest_framework.permissions import IsAuthenticated
from .models import User
from .serializers import UserSerializer
from apps.users.permissions import IsAdmin, IsAdminOrInstructor


class UserViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action == "list":
            return [IsAdmin()]
        return [IsAuthenticated()]

