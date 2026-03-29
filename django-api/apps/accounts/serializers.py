from rest_framework import serializers


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(min_length=8, max_length=128)


class AccountDeleteRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class AccountDeleteConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
