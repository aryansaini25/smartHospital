from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from billing.views import invoice_print_view

urlpatterns = [
    path('admin/', admin.site.urls),

    # Frontend template routes
    path('', include('frontend.urls')),

    # Invoice print (HTML page for browser print/PDF)
    path('billing/invoice/<int:bill_id>/print/', invoice_print_view, name='invoice-print'),

    # API routes
    path('api/accounts/', include('accounts.urls')),
    path('api/patients/', include('patients.urls')),
    path('api/doctors/', include('doctors.urls')),
    path('api/appointments/', include('appointments.urls')),
    path('api/billing/', include('billing.urls')),
    path('api/monitoring/', include('monitoring.urls')),
    path('api/staff/', include('staff.urls')),

    # JWT Auth
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)