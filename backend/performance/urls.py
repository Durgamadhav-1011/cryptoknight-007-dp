from django.urls import path
from .views import seed_data, login_view, list_dcs, list_riders, create_entry, list_entries, verify_entry, dashboard

urlpatterns = [
    path('seed/', seed_data),
    path('login/', login_view),
    path('dcs/', list_dcs),
    path('riders/', list_riders),
    path('entries/', create_entry),
    path('entries/list/', list_entries),
    path('entries/<str:entry_id>/verify/', verify_entry),
    path('dashboard/', dashboard),
]
