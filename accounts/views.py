from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .serializers import RegisterSerializer
from .permissions import IsAdmin

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        # 🛡️ Force role to 'patient' for public self-registration
        data = request.data.copy()
        data['role'] = 'patient'
        
        serializer = RegisterSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Patient account created successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class AdminCreateDoctorView(APIView):
    # 🔐 Only Admin (superuser) can create doctors
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def post(self, request):
        data = request.data.copy()
        data['role'] = 'doctor' # Enforce doctor role
        
        serializer = RegisterSerializer(data=data)
        if serializer.is_valid():
            user = serializer.save()
            # Mark as staff if needed, though role='doctor' is our primary check
            # user.is_staff = True 
            # user.save()
            return Response({"message": f"Doctor {user.username} created successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "phone": user.phone,
            "is_superuser": user.is_superuser
        })