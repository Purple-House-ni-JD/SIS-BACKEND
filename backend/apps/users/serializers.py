from rest_framework import serializers

from .models import InstructorProfile, StudentProfile, User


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
        read_only_fields = ["is_verified", "role"]


class AdminFullUserSerializer(serializers.ModelSerializer):
    student_profile = StudentProfileSerializer(required=False, allow_null=True)
    instructor_profile = InstructorProfileSerializer(required=False, allow_null=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "is_active",
            "is_verified",
            "student_profile",
            "instructor_profile",
        ]
        read_only_fields = ["id"]

    def update(self, instance, validated_data):
        sp_data = validated_data.pop("student_profile", serializers.empty)
        ip_data = validated_data.pop("instructor_profile", serializers.empty)
        instance = super().update(instance, validated_data)
        if sp_data is not serializers.empty and instance.role == "student":
            StudentProfile.objects.update_or_create(user=instance, defaults=sp_data or {})
        if ip_data is not serializers.empty and instance.role == "instructor":
            InstructorProfile.objects.update_or_create(user=instance, defaults=ip_data or {})
        return instance


class AdminCreateUserSerializer(serializers.ModelSerializer):
    student_profile = StudentProfileSerializer(required=False, write_only=True)
    instructor_profile = InstructorProfileSerializer(required=False, write_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "role", "student_profile", "instructor_profile"]
        read_only_fields = ["id"]
        extra_kwargs = {"email": {"required": True}}

    def validate(self, attrs):
        role = attrs["role"]
        if role == "admin":
            raise serializers.ValidationError({"role": "Admin accounts cannot be created through this endpoint."})
        if role == "student" and not attrs.get("student_profile"):
            raise serializers.ValidationError({"student_profile": "Required for students."})
        if role == "instructor" and not attrs.get("instructor_profile"):
            raise serializers.ValidationError({"instructor_profile": "Required for instructors."})
        if role == "student":
            attrs.pop("instructor_profile", None)
        if role == "instructor":
            attrs.pop("student_profile", None)
        return attrs

    def create(self, validated_data):
        sp = validated_data.pop("student_profile", None)
        ip = validated_data.pop("instructor_profile", None)
        user = User(
            username=validated_data["username"],
            email=validated_data.get("email", ""),
            first_name=validated_data.get("first_name", ""),
            last_name=validated_data.get("last_name", ""),
            role=validated_data["role"],
            is_active=False,
            is_verified=False,
        )
        user.set_unusable_password()
        user.save()
        if sp:
            StudentProfile.objects.create(user=user, **sp)
        if ip:
            InstructorProfile.objects.create(user=user, **ip)
        return user


class DisabledUserRegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField(required=False, allow_blank=True)
    password = serializers.CharField(required=False, allow_blank=True)
    re_password = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        raise serializers.ValidationError(
            "Accounts are created by an administrator. Use the link in your invitation email to activate your account.",
        )
