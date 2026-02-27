# Rider Performance and Cash Collection Tracker

Full-stack web app for distribution centers (DAV/BFF) to track rider delivery performance, pickup success, and cash collection.

## Stack
- Backend: Django + DRF + MongoEngine (MongoDB)
- Frontend: React + Vite

## Roles
1. **Owner**: View all assigned DC metrics.
2. **Admin**: View and verify rider entries for one assigned DC.
3. **Rider**: Submit daily entries only.

## Run backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py runserver
```

## Run frontend
```bash
cd frontend
npm install
npm run dev
```

## Seed users
```bash
curl -X POST http://localhost:8000/api/seed/
```

Default users:
- owner1 / owner123
- admin_dav / admin123
- admin_bff / admin123
- rider_dav_1 / rider123
- rider_dav_2 / rider123
- rider_bff_1 / rider123
