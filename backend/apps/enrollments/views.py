from rest_framework import viewsets, mixins
from rest_framework.permissions import IsAuthenticated
from .models import Enrollment
from .serializers import EnrollmentSerializer
from apps.users.permissions import IsAdmin, IsAdminOrInstructorOwnEnrollment


class EnrollmentViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet):
    serializer_class = EnrollmentSerializer

    def get_permissions(self):
        if self.action in ("create", "destroy"):
            return [IsAdminOrInstructorOwnEnrollment()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.role == "student":
            return Enrollment.objects.filter(student=user).select_related("student", "course")
        if user.role == "instructor":
            return Enrollment.objects.filter(course__instructor=user).select_related("student", "course")
        return Enrollment.objects.select_related("student", "course").all()
