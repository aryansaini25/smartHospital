from django.urls import path
from .views import (
    PatientProfileView, PatientListView, PatientDetailView,
    MedicalRecordListCreateView, AdmissionListCreateView, DischargeAPIView
)

urlpatterns = [
    path('me/', PatientProfileView.as_view(), name='patient-profile'),
    path('all/', PatientListView.as_view(), name='patient-list'),
    path('<int:pk>/', PatientDetailView.as_view(), name='patient-detail'),
    path('records/', MedicalRecordListCreateView.as_view(), name='medical-records'),
    path('admissions/', AdmissionListCreateView.as_view(), name='admissions'),
    path('admissions/<int:pk>/discharge/', DischargeAPIView.as_view(), name='discharge'),
]