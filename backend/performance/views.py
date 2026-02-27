from collections import defaultdict
from datetime import datetime

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import User, RiderEntry
from .serializers import to_user_payload, to_entry_payload, parse_date


def _authorized_dcs(user):
    if user.role == 'owner':
        return user.owned_dcs.split(',') if user.owned_dcs else []
    if user.assigned_dc:
        return [user.assigned_dc]
    return []


@api_view(['POST'])
def seed_data(request):
    if User.objects.count() == 0:
        User(username='owner1', password='owner123', role='owner', owned_dcs='DAV,BFF').save()
        User(username='admin_dav', password='admin123', role='admin', assigned_dc='DAV').save()
        User(username='admin_bff', password='admin123', role='admin', assigned_dc='BFF').save()
        User(username='rider_dav_1', password='rider123', role='rider', assigned_dc='DAV').save()
        User(username='rider_dav_2', password='rider123', role='rider', assigned_dc='DAV').save()
        User(username='rider_bff_1', password='rider123', role='rider', assigned_dc='BFF').save()
    return Response({'message': 'seed complete'})


@api_view(['POST'])
def login_view(request):
    username = request.data.get('username')
    password = request.data.get('password')

    user = User.objects(username=username, password=password).first()
    if not user:
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    return Response(to_user_payload(user))


@api_view(['GET'])
def list_dcs(request):
    return Response(['DAV', 'BFF'])


@api_view(['GET'])
def list_riders(request):
    dc = request.GET.get('dc')
    riders = User.objects(role='rider', assigned_dc=dc) if dc else User.objects(role='rider')
    return Response([{'username': r.username, 'dc': r.assigned_dc} for r in riders])


@api_view(['POST'])
def create_entry(request):
    data = request.data
    entry = RiderEntry(
        dc=data['dc'],
        rider_name=data['rider_name'],
        rider_username=data['rider_username'],
        entry_date=parse_date(data['entry_date']),
        total_ofd=int(data.get('total_ofd', 0)),
        successful_deliveries=int(data.get('successful_deliveries', 0)),
        total_pickup_assigned=int(data.get('total_pickup_assigned', 0)),
        successful_pickups=int(data.get('successful_pickups', 0)),
        total_cash_collection=float(data.get('total_cash_collection', 0)),
        total_cod_deposit=float(data.get('total_cod_deposit', 0)),
        total_upi_amount=float(data.get('total_upi_amount', 0)),
        denomination_breakdown=data.get('denomination_breakdown', {}),
    )
    entry.save()
    return Response(to_entry_payload(entry), status=status.HTTP_201_CREATED)


@api_view(['GET'])
def list_entries(request):
    username = request.GET.get('username')
    dc = request.GET.get('dc')
    date_str = request.GET.get('entry_date')

    query = RiderEntry.objects
    if username:
        query = query.filter(rider_username=username)
    if dc:
        query = query.filter(dc=dc)
    if date_str:
        query = query.filter(entry_date=parse_date(date_str))

    return Response([to_entry_payload(e) for e in query.order_by('-entry_date')])


@api_view(['POST'])
def verify_entry(request, entry_id):
    admin_username = request.data.get('admin_username')
    admin = User.objects(username=admin_username, role='admin').first()
    if not admin:
        return Response({'error': 'Admin user not found'}, status=status.HTTP_404_NOT_FOUND)

    entry = RiderEntry.objects(id=entry_id).first()
    if not entry:
        return Response({'error': 'Entry not found'}, status=status.HTTP_404_NOT_FOUND)
    if entry.dc != admin.assigned_dc:
        return Response({'error': 'Admin can only verify entries in assigned DC'}, status=status.HTTP_403_FORBIDDEN)

    entry.verified = True
    entry.verified_by = admin.username
    entry.updated_at = datetime.utcnow()
    entry.save()
    return Response(to_entry_payload(entry))


@api_view(['GET'])
def dashboard(request):
    username = request.GET.get('username')
    user = User.objects(username=username).first() if username else None

    entries = RiderEntry.objects
    if user:
        allowed = _authorized_dcs(user)
        if user.role in ['owner', 'admin']:
            entries = entries.filter(dc__in=allowed)
        elif user.role == 'rider':
            entries = entries.filter(rider_username=user.username)

    dc_summary = defaultdict(lambda: {
        'delivery_success_pct': 0,
        'pickup_success_pct': 0,
        'cash_total': 0,
        'upi_total': 0,
        'cod_total': 0,
        'entries': 0,
    })

    monthly_totals = defaultdict(lambda: {
        'ofd': 0,
        'deliveries': 0,
        'pickup_assigned': 0,
        'pickup_success': 0,
        'cash': 0,
        'upi': 0,
    })

    for e in entries:
        dc_summary[e.dc]['delivery_success_pct'] += e.delivery_success_pct
        dc_summary[e.dc]['pickup_success_pct'] += e.pickup_success_pct
        dc_summary[e.dc]['cash_total'] += e.total_cash_collection
        dc_summary[e.dc]['upi_total'] += e.total_upi_amount
        dc_summary[e.dc]['cod_total'] += e.total_cod_deposit
        dc_summary[e.dc]['entries'] += 1

        month_key = e.entry_date.strftime('%Y-%m')
        monthly_totals[month_key]['ofd'] += e.total_ofd
        monthly_totals[month_key]['deliveries'] += e.successful_deliveries
        monthly_totals[month_key]['pickup_assigned'] += e.total_pickup_assigned
        monthly_totals[month_key]['pickup_success'] += e.successful_pickups
        monthly_totals[month_key]['cash'] += e.total_cash_collection
        monthly_totals[month_key]['upi'] += e.total_upi_amount

    normalized_dc = {}
    for dc, values in dc_summary.items():
        count = values['entries'] or 1
        normalized_dc[dc] = {
            'delivery_success_pct': round(values['delivery_success_pct'] / count, 2),
            'pickup_success_pct': round(values['pickup_success_pct'] / count, 2),
            'cash_total': round(values['cash_total'], 2),
            'upi_total': round(values['upi_total'], 2),
            'cod_total': round(values['cod_total'], 2),
        }

    return Response({
        'dc_summary': normalized_dc,
        'monthly_totals': monthly_totals,
    })
