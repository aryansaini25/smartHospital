from django.urls import path
from .views import RegisterView, MeView, AdminCreateDoctorView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('me/', MeView.as_view(), name='me'),
    path('admin/create-doctor/', AdminCreateDoctorView.as_view(), name='admin-create-doctor'),
]