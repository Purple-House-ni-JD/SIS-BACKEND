# pyrefly: ignore [missing-import]
from rest_framework import viewsets, mixins
from rest_framework.permissions import IsAuthenticated
from .models import User, Course
from .serializers import UserSerializer, CourseSerializer
from apps.users.permissions import IsAdmin, IsAdminOrInstructor


class UserViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action == "list":
            return [IsAdmin()]
        return [IsAuthenticated()]

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.select_related("instructor").all()
    serializer_class = CourseSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAdminOrInstructor()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.role == "instructor":
            return Course.objects.filter(instructor=user)
        if user.role == "student":
            return Course.objects.filter(enrollments__student=user).distinct()
        return Course.objects.all()
