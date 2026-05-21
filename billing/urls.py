from django.urls import path
from .views import CreateBillView, PatientBillView, RecordPaymentView, RevenueSummaryView, invoice_print_view

urlpatterns = [
    path('create/<int:appointment_id>/', CreateBillView.as_view()),
    path('view/<int:appointment_id>/', PatientBillView.as_view()),
    path('pay/<int:bill_id>/', RecordPaymentView.as_view()),
    path('revenue/', RevenueSummaryView.as_view()),
    path('invoice/<int:bill_id>/print/', invoice_print_view, name='invoice-print'),
]