from djoser.serializers import UserCreateSerializer as BaseUserCreateSerializer
from rest_framework import serializers
from .models import User, StudentProfile, InstructorProfile, Course


class StudentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = ["student_id", "program", "year_level"]


class InstructorProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = InstructorProfile
        fields = ["employee_id", "department"]


class UserSerializer(serializers.ModelSerializer):
    student_profile = StudentProfileSerializer(read_only=True)
    instructor_profile = InstructorProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "role", "is_verified", "student_profile", "instructor_profile"]
        read_only_fields = ["is_verified"]


class UserCreateSerializer(BaseUserCreateSerializer):
    class Meta(BaseUserCreateSerializer.Meta):
        model = User
        fields = ["id", "username", "email", "password", "re_password", "first_name", "last_name", "role"]

class CourseSerializer(serializers.ModelSerializer):
    instructor_name = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ["id", "code", "title", "description", "instructor", "instructor_name", "created_at"]
        read_only_fields = ["created_at"]

    def get_instructor_name(self, obj):
        return obj.instructor.get_full_name() or obj.instructor.username

