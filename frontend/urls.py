from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('dashboard/patient/', views.dashboard_patient_view, name='dashboard_patient'),
    path('dashboard/doctor/', views.dashboard_doctor_view, name='dashboard_doctor'),
    path('dashboard/admin/', views.dashboard_admin_view, name='dashboard_admin'),
]
