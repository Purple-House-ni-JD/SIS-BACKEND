from rest_framework import viewsets, mixins
from rest_framework.permissions import IsAuthenticated
from .models import Grade
from .serializers import GradeSerializer
from apps.users.permissions import IsAdminOrInstructorOwnGrade


class GradeViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    serializer_class = GradeSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update"):
            return [IsAdminOrInstructorOwnGrade()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.role == "student":
            return Grade.objects.filter(enrollment__student=user).select_related("enrollment__student", "enrollment__course")
        if user.role == "instructor":
            return Grade.objects.filter(enrollment__course__instructor=user).select_related("enrollment__student", "enrollment__course")
        return Grade.objects.select_related("enrollment__student", "enrollment__course").all()
