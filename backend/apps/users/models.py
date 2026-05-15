from django.contrib.auth.models import AbstractUser
from django.db import models

class InstructorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="instructor_profile")
    employee_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)

    class Meta:
        indexes = [
            models.Index(fields=["department"]),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.employee_id}"