from django.contrib.auth import get_user_model 
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Note 

User = get_user_model()

class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(min_length=3,max_length=150)
    password = serializers.CharField(write_only=True,max_length=128)
    email = serializers.EmailField(required=False,allow_blank=True)

    def validate_username(self,value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("That username is already taken.")
        return value
    def validate(self, attrs):
        validate_password(attrs["password"],user=User(username=attrs["username"]))
        return attrs

    def create(self,validated_data):
        return User.objects.create_user(
            username=validated_data["username"],
            password=validated_data["password"],
            email=validated_data.get("email",""),
        )

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note 
        fields = ["id","title","content","created_at","updated_at"]
        read_only_fields = ["id","created_at","updated_at"]

        