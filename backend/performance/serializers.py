from datetime import date


def to_user_payload(user):
    return {
        'id': str(user.id),
        'username': user.username,
        'role': user.role,
        'owned_dcs': user.owned_dcs.split(',') if user.owned_dcs else [],
        'assigned_dc': user.assigned_dc,
    }


def to_entry_payload(entry):
    return {
        'id': str(entry.id),
        'dc': entry.dc,
        'rider_name': entry.rider_name,
        'rider_username': entry.rider_username,
        'entry_date': entry.entry_date.isoformat(),
        'total_ofd': entry.total_ofd,
        'successful_deliveries': entry.successful_deliveries,
        'delivery_success_pct': round(entry.delivery_success_pct, 2),
        'total_pickup_assigned': entry.total_pickup_assigned,
        'successful_pickups': entry.successful_pickups,
        'pickup_success_pct': round(entry.pickup_success_pct, 2),
        'total_cash_collection': entry.total_cash_collection,
        'total_cod_deposit': entry.total_cod_deposit,
        'total_upi_amount': entry.total_upi_amount,
        'denomination_breakdown': entry.denomination_breakdown,
        'verified': entry.verified,
        'verified_by': entry.verified_by,
    }


def parse_date(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(value)
