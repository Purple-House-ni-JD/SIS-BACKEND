from rest_framework import viewsets, mixins
from rest_framework.permissions import IsAuthenticated
from .models import Announcement
from .serializers import AnnouncementSerializer
from apps.users.permissions import IsAdmin, IsAdminOrInstructor


class AnnouncementViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet):
    queryset = Announcement.objects.select_related("created_by").all()
    serializer_class = AnnouncementSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsAdminOrInstructor()]
        if self.action == "destroy":
            return [IsAdmin()]
        return [IsAuthenticated()]
