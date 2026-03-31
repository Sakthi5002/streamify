from rest_framework import serializers
from .models import User, Profile


class RegisterSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    Converts JSON → Python objects → validates → saves to DB
    """
    password = serializers.CharField(
        min_length=8,
        write_only=True,  # Never include in response
        style={'input_type': 'password'}
    )
    
    class Meta:
        model = User  # The User model we're serializing
        fields = ['id', 'username', 'email', 'password']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def create(self, validated_data):
        """
        Override create() to use create_user() instead of create()
        create_user() handles password hashing
        """
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for retrieving user details (ME endpoint)
    """
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'date_joined']
        read_only_fields = ['id', 'date_joined']  # Can't modify these fields
    
