from django.urls import path
from .views import (
    DoctorProfileView, DoctorListView, AvailabilityCreateView,
    DoctorStatusUpdateAPIView, LeaveRequestListCreateAPIView, DoctorSlotsView,
    DoctorAdminDetailView
)

urlpatterns = [
    path('me/', DoctorProfileView.as_view()),
    path('me/status/', DoctorStatusUpdateAPIView.as_view()),
    path('all/', DoctorListView.as_view()),
    path('admin/all/<int:pk>/', DoctorAdminDetailView.as_view()),
    path('availability/add/', AvailabilityCreateView.as_view()),
    path('leave-requests/', LeaveRequestListCreateAPIView.as_view()),
    path('<int:doctor_id>/slots/', DoctorSlotsView.as_view()),
]