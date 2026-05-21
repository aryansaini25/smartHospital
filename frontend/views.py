from django.shortcuts import render

def home_view(request):
    return render(request, 'home.html')

def login_view(request):
    return render(request, 'login.html')

def register_view(request):
    return render(request, 'register.html')

def dashboard_patient_view(request):
    return render(request, 'dashboard_patient.html')

def dashboard_doctor_view(request):
    return render(request, 'dashboard_doctor.html')

def dashboard_admin_view(request):
    return render(request, 'dashboard_admin.html')
