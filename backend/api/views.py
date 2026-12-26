from django.conf import settings
from django.contrib.auth import authenticate
from rest_framework import status 
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .auth import jwt_required
from .jwt_utils import create_access_token
from .models import Note 
from .serializers import LoginSerializer , NoteSerializer , RegisterSerializer

def user_json(user):
    return {"id":user.id,"username":user.username,"email":user.email}

@api_view(["GET"])
def health(request):
    return Response({"status":"ok"})

@api_view(["POST"])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    return Response(user_json(user),status=status.HTTP_201_CREATED)


@api_view(["POST"])
def login(request):
    serializer = LoginSerializer(data = request.data)
    serializer.is_valid(raise_exception=True)
    user = authenticate(
        username = serializer.validated_data["username"],
        password = serializer.validated_data["password"],
    )
    if user is None:
        return Response({"details":"Invalid username or password"},status=status.HTTP_401_UNAUTHORIZED)
    return Response({
        "access_token":create_access_token(user.id),
        "token_type":"Bearer",
        "expires_in": settings.JWT_ACCESS_MINUTES * 60,
        "user": user_json(user),
    })

@api_view(["GET"])
@jwt_required
def me(request):
    return Response(user_json(request.jwt_user))


@api_view(["GET","POST"])
@jwt_required
def note_list(request):
    if request.method == "GET":
        notes = Note.objects.filter(owner=request.jwt_user)
        return Response(NoteSerializer(notes,many=True).data)
    serializer = NoteSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(owner=request.jwt_user)
    return Response(serializer.data,status=status.HTTP_201_CREATED)

@api_view(["GET","PUT","PATCH","DELETE"])
@jwt_required 
def note_detail(request,pk):
    try:
        note = Note.objects.get(pk=pk,owner=request.jwt_user)
    except Note.DoesNotExist:
        return Response({"details":"Note not found"},status=status.HTTP_404_NOT_FOUND)
    if request.method == "GET":
        return Response(NoteSerializer(note).data)
    if request.method == "DELETE":
        note.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    serializer = NoteSerializer(note, data=request.data , partial=request.method=="PATCH")
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)
