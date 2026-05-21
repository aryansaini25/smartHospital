from django.urls import path
from .views import (
    BookAppointmentView, PatientAppointmentList, DoctorAppointmentList,
    CreatePrescriptionView, PatientPrescriptionView,
    QueueTokenListView, QueueStatusUpdateView
)

urlpatterns = [
    path('book/', BookAppointmentView.as_view()),
    path('patient/', PatientAppointmentList.as_view()),
    path('doctor/', DoctorAppointmentList.as_view()),
    path('prescription/create/<int:appointment_id>/', CreatePrescriptionView.as_view()),
    path('prescription/view/<int:appointment_id>/', PatientPrescriptionView.as_view()),
    path('queue/', QueueTokenListView.as_view()),
    path('queue/update/<int:pk>/', QueueStatusUpdateView.as_view()),
]