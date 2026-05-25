# Genergy Excise Stamp ERP

Lightweight ERP-style system for excise stamp inventory management and Word request generation.

## Stack
- Frontend: Next.js (App Router) + React + TypeScript + Tailwind
- Backend: FastAPI + SQLAlchemy + PostgreSQL
- Documents: docxtpl + python-docx

## Monorepo layout
- `backend/` FastAPI API, business logic, audit trail
- `frontend/` Next.js dashboard UI

## Run backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Run frontend
```bash
cd frontend
npm install
npm run dev
```

## Core features implemented
- Warehouse / volume master data CRUD
- Incoming, write-off, transfer operations
- Negative-balance prevention
- Volume normalization (`1L`, `1 L`, `1л` => `1l` canonical)
- Automatic balance recalculation from operation history
- Soft-delete and restore operations
- Full audit logs with before/after values
- DOCX generation from uploaded template with placeholder replacement
- PDF export endpoint (requires libreoffice on host)

## Planned expansions
Architecture is ready for OCR, Excel import/export, Telegram bot, barcode scanning, RBAC and notifications.
