from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = (
        ("admin", "Admin"),
        ("instructor", "Instructor"),
        ("student", "Student"),
    )

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    is_verified = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        indexes = [
            models.Index(fields=["role"]),
            models.Index(fields=["email"]),
        ]

    def __str__(self):
        return f"{self.username} ({self.role})"


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student_profile")
    student_id = models.CharField(max_length=20, unique=True)
    program = models.CharField(max_length=100)
    year_level = models.IntegerField()

    class Meta:
        indexes = [
            models.Index(fields=["program"]),
            models.Index(fields=["year_level"]),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.student_id}"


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