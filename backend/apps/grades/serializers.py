from rest_framework import serializers
from .models import Grade


class GradeSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    course_title = serializers.SerializerMethodField()

    class Meta:
        model = Grade
        fields = ["id", "enrollment", "student_name", "course_title", "score", "remarks", "updated_at"]
        read_only_fields = ["updated_at"]

    def get_student_name(self, obj):
        return obj.enrollment.student.get_full_name() or obj.enrollment.student.username

    def get_course_title(self, obj):
        return f"{obj.enrollment.course.code} - {obj.enrollment.course.title}"

    def validate(self, attrs):
        request = self.context.get("request")
        enrollment = attrs.get("enrollment") or getattr(self.instance, "enrollment", None)
        if request and request.user.role == "instructor" and enrollment and enrollment.course.instructor != request.user:
            raise serializers.ValidationError("Instructors can only grade students in their own courses.")
        return attrs
