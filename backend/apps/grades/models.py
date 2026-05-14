from django.db import models
from apps.enrollments.models import Enrollment


class Grade(models.Model):
    enrollment = models.OneToOneField(Enrollment, on_delete=models.CASCADE, related_name="grade")
    score = models.FloatField()
    remarks = models.CharField(max_length=50)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["enrollment"]),
        ]

    def __str__(self):
        return f"{self.enrollment} - {self.score}"