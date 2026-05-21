from rest_framework import generics, permissions
from .models import Department, StaffProfile, Shift, PerformanceMetric
from .serializers import DepartmentSerializer, StaffProfileSerializer, ShiftSerializer, PerformanceMetricSerializer
from accounts.permissions import IsAdmin

class DepartmentListCreateAPIView(generics.ListCreateAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated(), IsAdmin()]
        return super().get_permissions()

class StaffProfileListCreateAPIView(generics.ListCreateAPIView):
    queryset = StaffProfile.objects.all()
    serializer_class = StaffProfileSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

class ShiftListCreateAPIView(generics.ListCreateAPIView):
    queryset = Shift.objects.all()
    serializer_class = ShiftSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Shift.objects.all()
        if self.request.user.role != 'admin':
            qs = qs.filter(user=self.request.user)
        
        start = self.request.query_params.get('start')
        end = self.request.query_params.get('end')
        if start:
            qs = qs.filter(start_time__gte=start)
        if end:
            qs = qs.filter(end_time__lte=end)
        return qs.order_by('start_time')

    def perform_create(self, serializer):
        serializer.save()

class PerformanceMetricListCreateAPIView(generics.ListCreateAPIView):
    queryset = PerformanceMetric.objects.all()
    serializer_class = PerformanceMetricSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role == 'admin':
            return PerformanceMetric.objects.all()
        return PerformanceMetric.objects.filter(user=self.request.user)
