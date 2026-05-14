from rest_framework import serializers
from .models import Course


class CourseSerializer(serializers.ModelSerializer):
    instructor_name = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ["id", "code", "title", "description", "instructor", "instructor_name", "created_at"]
        read_only_fields = ["created_at"]
        extra_kwargs = {"instructor": {"required": False}}

    def get_instructor_name(self, obj):
        return obj.instructor.get_full_name() or obj.instructor.username

    def validate(self, attrs):
        request = self.context.get("request")
        if request and request.user.role == "instructor":
            requested_instructor = attrs.get("instructor", getattr(self.instance, "instructor", None) if self.instance else None)
            if requested_instructor and requested_instructor != request.user:
                raise serializers.ValidationError({"instructor": "Instructors can only assign themselves as course instructor."})
        return attrs

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user.role == "instructor":
            validated_data["instructor"] = request.user
        return super().create(validated_data)
