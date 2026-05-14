from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Course
from .serializers import CourseSerializer
from apps.users.permissions import IsAdmin, IsAdminOrInstructorOwnCourse


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.select_related("instructor").all()
    serializer_class = CourseSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAdminOrInstructorOwnCourse()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.role == "instructor":
            return Course.objects.filter(instructor=user)
        if user.role == "student":
            return Course.objects.filter(enrollments__student=user).distinct()
        return Course.objects.all()
