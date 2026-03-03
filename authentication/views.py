import jwt
from datetime import datetime, timedelta
from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import authenticate
from .serializers import RegisterSerializer, LoginSerializer, UserSerializer
from .models import User

def generate_jwt(user):
    payload = {
        'id': str(user.id),
        'email': user.email,
        'role': user.role,
        'exp': datetime.utcnow() + timedelta(hours=2),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')

class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                "success": True,
                "message": "Account created successfully",
                "user": UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            role = serializer.validated_data['role']

            user = authenticate(username=email, password=password)
            if user:
                if user.role == role:
                    token = generate_jwt(user)
                    response = Response({
                        "success": True,
                        "role": user.role,
                        "token": token
                    })
                    return response
                else:
                    print(f"DEBUG: Login failed for {email} - Role mismatch. Expected {role}, got {user.role}")
                    return Response({"success": False, "message": "Role mismatch"}, status=status.HTTP_401_UNAUTHORIZED)
            
            print(f"DEBUG: Login failed for {email} - Authentication failed (invalid credentials or user not found)")
            return Response({"success": False, "message": "Invalid credentials or role"}, status=status.HTTP_401_UNAUTHORIZED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
