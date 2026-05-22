from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError as DjangoValidationError
from djoser import utils
from rest_framework import permissions, serializers, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

User = get_user_model()


class UserActivationSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)
    re_password = serializers.CharField(write_only=True, required=False, allow_blank=True)
    first_name = serializers.CharField(required=False, allow_blank=True)
    last_name = serializers.CharField(required=False, allow_blank=True)

    default_error_messages = {
        "already_active": "This account is already verified.",
    }

    def validate(self, attrs):
        try:
            uid = utils.decode_uid(attrs["uid"])
            self.user = User.objects.get(pk=uid)
        except (User.DoesNotExist, ValueError, TypeError, OverflowError):
            raise serializers.ValidationError({"uid": "Invalid user identifier."})
        if not default_token_generator.check_token(self.user, attrs["token"]):
            raise serializers.ValidationError({"token": "Invalid or expired token."})
        if self.user.is_verified:
            raise PermissionDenied(self.error_messages["already_active"])
        u = self.user
        if not u.has_usable_password():
            pw = (attrs.get("password") or "").strip()
            if not pw:
                raise serializers.ValidationError({"password": "Password is required to complete your account."})
            if pw != (attrs.get("re_password") or "").strip():
                raise serializers.ValidationError({"re_password": "Passwords do not match."})
            try:
                validate_password(pw, u)
            except DjangoValidationError as e:
                raise serializers.ValidationError({"password": list(e.messages)})
        else:
            pw = (attrs.get("password") or "").strip()
            if pw:
                if pw != (attrs.get("re_password") or "").strip():
                    raise serializers.ValidationError({"re_password": "Passwords do not match."})
                try:
                    validate_password(pw, u)
                except DjangoValidationError as e:
                    raise serializers.ValidationError({"password": list(e.messages)})
        return attrs


class UserActivationView(APIView):
    permission_classes = (permissions.AllowAny,)

    def post(self, request):
        serializer = UserActivationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.user
        d = serializer.validated_data
        pw = (d.get("password") or "").strip()
        if pw:
            user.set_password(pw)
        if d.get("first_name") is not None:
            user.first_name = d["first_name"]
        if d.get("last_name") is not None:
            user.last_name = d["last_name"]
        user.is_active = True
        user.is_verified = True
        user.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
    

# from django.contrib.auth.hashers import make_password

# hashed_password = make_password("defaultpassword")
# print(hashed_password)
