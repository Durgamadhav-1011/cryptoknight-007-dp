from datetime import datetime
from mongoengine import Document, StringField, DateField, IntField, FloatField, DictField, DateTimeField, BooleanField


class User(Document):
    username = StringField(required=True, unique=True)
    password = StringField(required=True)
    role = StringField(required=True, choices=['owner', 'admin', 'rider'])
    owned_dcs = StringField()  # comma separated for owners
    assigned_dc = StringField()  # single DC for admin/rider
    created_at = DateTimeField(default=datetime.utcnow)


class RiderEntry(Document):
    dc = StringField(required=True, choices=['DAV', 'BFF'])
    rider_name = StringField(required=True)
    rider_username = StringField(required=True)
    entry_date = DateField(required=True)

    total_ofd = IntField(default=0)
    successful_deliveries = IntField(default=0)
    delivery_success_pct = FloatField(default=0)

    total_pickup_assigned = IntField(default=0)
    successful_pickups = IntField(default=0)
    pickup_success_pct = FloatField(default=0)

    total_cash_collection = FloatField(default=0)
    total_cod_deposit = FloatField(default=0)
    total_upi_amount = FloatField(default=0)
    denomination_breakdown = DictField(default=dict)

    verified = BooleanField(default=False)
    verified_by = StringField()
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {
        'indexes': ['dc', 'rider_username', 'entry_date']
    }

    def clean(self):
        self.delivery_success_pct = (self.successful_deliveries / self.total_ofd * 100) if self.total_ofd else 0
        self.pickup_success_pct = (self.successful_pickups / self.total_pickup_assigned * 100) if self.total_pickup_assigned else 0
        self.updated_at = datetime.utcnow()
