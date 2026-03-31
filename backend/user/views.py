from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny

from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .serializers import RegisterSerializer, UserSerializer


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom Lo gin Serializer using JWT
    Extends TokenObtainPairSerializer to include user data in response
    """
    def validate(self, attrs):
        # Call parent validate() which authenticates user
        data = super().validate(attrs)
        
        # Add custom user info to the token response
        data['user'] = UserSerializer(self.user).data
        
        return data


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Login endpoint that returns JWT tokens + user info
    
    POST /api/users/login/
    {
        "username": "john",
        "password": "secure123"
    }
    
    Response:
    {
        "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
        "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
        "user": { ... user details ... }
    }
    """
    serializer_class = CustomTokenObtainPairSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """
    Handle user registration with JWT tokens
    
    POST /api/users/register/
    {
        "username": "john",
        "email": "john@example.com",
        "password": "secure123"
    }
    
    Response: User data + access & refresh tokens
    """
    serializer = RegisterSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.save()
        
        # Generate JWT tokens for newly registered user
        # RefreshToken.for_user() creates both access + refresh tokens
        from rest_framework_simplejwt.tokens import RefreshToken
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'refresh': str(refresh),              # Refresh token (long-lived: 7 days)
            'access': str(refresh.access_token)   # Access token (short-lived: 15 minutes)
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me(request):
    """
    Get current logged-in user details.
    
    GET /api/users/me/
    Header: Authorization: Bearer <access_token>
    
    Returns: Current user object
    """
    # request.user is automatically set by Django when JWT is valid
    serializer = UserSerializer(request.user)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token(request):
    """
    Refresh access token using refresh token
    
    POST /api/users/token/refresh/
    {
        "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
    }
    
    Response:
    {
        "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
    }
    """
    from rest_framework_simplejwt.views import TokenRefreshView
    return TokenRefreshView.as_view()(request)

