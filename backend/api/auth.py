from functools import wraps
from django.contrib.auth import get_user_model
from rest_framework import status 
from rest_framework.response import Response

from .jwt_utils import TokenError , decode_access_token

User = get_user_model()

def _unauthorized(message):
    return Response(
        {"detail":message},
        status=status.HTTP_401_UNAUTHORIZED,
        headers={"WWW-Authenticate":"Bearer"},
    )

def jwt_required(view):
    @wraps(view)
    def wrapper(request , *args , **kwargs):
        scheme , _, token = request.headers.get("Authorization","").partition(" ")
        if scheme.lower() != "bearer" or not token.strip():
            return _unauthorized("Missing bearer token")
        try:
            payload = decode_access_token(token.strip())
        except TokenError as exc:
            return _unauthorized(str(exc))

        try:
            user = User.objects.get(pk=int(payload["sub"]),is_active=True)
        except (User.DoesNotExist,ValueError):
            return _unauthorized("User not found")
        request.jwt_user = user 
        return view(request,*args,**kwargs)
    return wrapper
