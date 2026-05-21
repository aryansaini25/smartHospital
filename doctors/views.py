from rest_framework import generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from datetime import datetime, timedelta
from .models import Doctor, Availability, LeaveRequest
from .serializers import DoctorSerializer, AvailabilitySerializer, LeaveRequestSerializer
from accounts.permissions import IsDoctor, IsAdmin
from staff.models import Shift
from appointments.models import Appointment

# Doctor profile
class DoctorProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctor]

    def get_object(self):
        return self.request.user.doctor_profile


# List all doctors (for patients/admin)
class DoctorListView(generics.ListCreateAPIView):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated(), IsAdmin()]
        return [permissions.AllowAny()]

class DoctorAdminDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]


# Add availability
class AvailabilityCreateView(generics.CreateAPIView):
    serializer_class = AvailabilitySerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctor]

    def perform_create(self, serializer):
        serializer.save(doctor=self.request.user.doctor_profile)

class DoctorStatusUpdateAPIView(generics.UpdateAPIView):
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated, IsDoctor]

    def get_object(self):
        return self.request.user.doctor_profile

class LeaveRequestListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = LeaveRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role == 'doctor':
            return LeaveRequest.objects.filter(doctor=self.request.user.doctor_profile)
        return LeaveRequest.objects.all()

    def perform_create(self, serializer):
        if self.request.user.role == 'doctor':
            serializer.save(doctor=self.request.user.doctor_profile)
        else:
            serializer.save()

class DoctorSlotsView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, doctor_id):
        date_str = request.query_params.get('date')
        if not date_str:
            return Response({"error": "Date parameter is required (YYYY-MM-DD)"}, status=400)
        
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
            doctor = Doctor.objects.get(id=doctor_id)
        except (ValueError, Doctor.DoesNotExist):
            return Response({"error": "Invalid date or doctor ID"}, status=400)

        # Get shifts for this doctor on this day
        shifts = Shift.objects.filter(
            user=doctor.user,
            start_time__date=date_obj
        ).order_by('start_time')

        # Get existing appointments
        appointments = Appointment.objects.filter(
            doctor=doctor,
            date=date_obj
        ).exclude(status__in=['cancelled', 'completed'])

        booked_times = [a.time for a in appointments]

        slots = []
        duration = doctor.consultation_duration
        
        for shift in shifts:
            current_time = shift.start_time
            end_time = shift.end_time
            
            while current_time + timedelta(minutes=duration) <= end_time:
                slot_time = current_time.time()
                is_available = slot_time not in booked_times
                
                slots.append({
                    "time": slot_time.strftime('%H:%M'),
                    "available": is_available
                })
                current_time += timedelta(minutes=duration)

        return Response({
            "doctor": doctor.user.username,
            "date": date_str,
            "duration": duration,
            "slots": slots
        })