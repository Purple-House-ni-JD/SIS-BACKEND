from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.users.auth_views import UserActivationView
from apps.users.views import UserViewSet
from apps.courses.views import CourseViewSet
from apps.announcements.views import AnnouncementViewSet
from apps.grades.views import GradeViewSet
from apps.enrollments.views import EnrollmentViewSet

router = DefaultRouter()
router.register(r"users", UserViewSet, basename="users")
router.register(r"courses", CourseViewSet, basename="courses")
router.register(r"announcements", AnnouncementViewSet, basename="announcements")
router.register(r"grades", GradeViewSet, basename="grades")
router.register(r"enrollments", EnrollmentViewSet, basename="enrollments")


urlpatterns = [
    path("admin/", admin.site.urls),
    path("auth/users/activation/", UserActivationView.as_view(), name="sis-user-activation"),
    path("auth/", include("djoser.urls")),
    path("auth/", include("djoser.urls.jwt")),
    path("api/", include(router.urls)),
]
