# Appli Support Informatique

Ce dépôt contient une application Django minimaliste + structure prévue pour FastAPI.

Pré-requis: Python 3.10+, pip

Installation (PowerShell):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

Start FastAPI (separate terminal):

```powershell
.venv\Scripts\python.exe -m uvicorn fastapi_app.main:app --reload
```
```

Accéder à:
- http://127.0.0.1:8000/ (front)
- http://127.0.0.1:8000/admin/ (Django admin)
