from rest_framework import serializers
from .models import Course


class CourseSerializer(serializers.ModelSerializer):
    instructor_name = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ["id", "code", "title", "description", "instructor", "instructor_name", "created_at"]
        read_only_fields = ["created_at"]

    def get_instructor_name(self, obj):
        return obj.instructor.get_full_name() or obj.instructor.username
