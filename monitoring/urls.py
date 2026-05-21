from django.urls import path
from .views import (
    VitalSignListView, SimulateVitalsView,
    BedListCreateView, BedDetailView, BedStatsView, TransferPatientView, DischargePatientBedView,
    AssignBedView, PatientBedView,
    InventoryListCreateView, InventoryDetailView, StockUpdateView, InventoryStatsView,
    AlertListView, ResolveAlertView,
)

urlpatterns = [
    # Vitals
    path('vitals/', VitalSignListView.as_view()),
    path('vitals/simulate/', SimulateVitalsView.as_view()),
    # Beds — specific paths BEFORE generic <int:pk>
    path('beds/', BedListCreateView.as_view()),
    path('beds/stats/', BedStatsView.as_view()),
    path('beds/assign/', AssignBedView.as_view()),
    path('beds/transfer/', TransferPatientView.as_view()),
    path('beds/<int:bed_id>/discharge/', DischargePatientBedView.as_view()),
    path('beds/<int:pk>/', BedDetailView.as_view()),
    path('patient-bed/', PatientBedView.as_view()),
    # Inventory — specific paths BEFORE generic <int:pk>
    path('inventory/', InventoryListCreateView.as_view()),
    path('inventory/stats/', InventoryStatsView.as_view()),
    path('inventory/<int:pk>/stock/', StockUpdateView.as_view()),
    path('inventory/<int:pk>/', InventoryDetailView.as_view()),
    # Alerts
    path('alerts/', AlertListView.as_view()),
    path('alerts/resolve/<int:pk>/', ResolveAlertView.as_view()),
]
