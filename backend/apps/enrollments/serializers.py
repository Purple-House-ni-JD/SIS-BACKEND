
from rest_framework import serializers
from .models import Enrollment


class EnrollmentSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    course_title = serializers.SerializerMethodField()

    class Meta:
        model = Enrollment
        fields = ["id", "student", "student_name", "course", "course_title", "enrolled_at"]
        read_only_fields = ["enrolled_at"]

    def get_student_name(self, obj):
        return obj.student.get_full_name() or obj.student.username

    def get_course_title(self, obj):
        return f"{obj.course.code} - {obj.course.title}"

    def validate(self, attrs):
        request = self.context.get("request")
        student = attrs.get("student")
        course = attrs.get("course")
        if student and student.role != "student":
            raise serializers.ValidationError("Only users with the student role can be enrolled.")
        if request and request.user.role == "instructor" and course and course.instructor != request.user:
            raise serializers.ValidationError("Instructors can only enroll students in their own courses.")
        return attrs
