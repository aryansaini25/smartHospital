from rest_framework import serializers
from .models import VitalSign, Bed, Inventory, Alert, StockTransaction

class VitalSignSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.user.username', read_only=True)
    class Meta:
        model = VitalSign
        fields = '__all__'

class BedSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.user.username', read_only=True, default=None)
    class Meta:
        model = Bed
        fields = '__all__'

class StockTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockTransaction
        fields = '__all__'
        read_only_fields = ['created_at']

class InventorySerializer(serializers.ModelSerializer):
    is_low_stock = serializers.SerializerMethodField()
    recent_transactions = serializers.SerializerMethodField()

    def get_is_low_stock(self, obj):
        return obj.quantity <= obj.threshold

    def get_recent_transactions(self, obj):
        txns = obj.transactions.order_by('-created_at')[:5]
        return StockTransactionSerializer(txns, many=True).data

    class Meta:
        model = Inventory
        fields = '__all__'

class AlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = Alert
        fields = '__all__'
