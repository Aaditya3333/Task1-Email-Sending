# FastAPI Email Sender (SMTP)

## 1) Create & activate virtual environment (Windows PowerShell)

Run these commands **inside this folder**:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If activation is blocked, run (once) and then activate again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## 2) Install dependencies

```powershell
pip install -r requirements.txt
```

## 3) Configure environment variables

Copy `.env.example` to `.env` and edit values:

- `SMTP_HOST`
- `SMTP_PORT`
- `SMTP_USERNAME`
- `SMTP_PASSWORD`
- `SMTP_FROM`

### Gmail note
If you use Gmail, you typically need an **App Password** (not your normal password).

## 4) Run the FastAPI server

```powershell
uvicorn main:app --reload
```

Open:
- http://127.0.0.1:8000/docs

## 5) Send an email

Use the Swagger UI (`/docs`) or `curl`:

```powershell
curl -X POST "http://127.0.0.1:8000/send-email" `
  -H "Content-Type: application/json" `
  -d '{"to":"receiver@example.com","subject":"Hello","body":"Test email from FastAPI"}'
```
