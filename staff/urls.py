from django.urls import path
from .views import (
    DepartmentListCreateAPIView, StaffProfileListCreateAPIView,
    ShiftListCreateAPIView, PerformanceMetricListCreateAPIView
)

urlpatterns = [
    path('departments/', DepartmentListCreateAPIView.as_view(), name='departments-list'),
    path('profiles/', StaffProfileListCreateAPIView.as_view(), name='staff-profiles'),
    path('shifts/', ShiftListCreateAPIView.as_view(), name='shifts-list'),
    path('performance/', PerformanceMetricListCreateAPIView.as_view(), name='performance-list'),
]
