from __future__ import annotations
from email.message import EmailMessage
from typing import Annotated
import aiosmtplib
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
import os

load_dotenv()

app = FastAPI(title="Email Sender API")

class EmailRequest(BaseModel):
    to: EmailStr
    subject: str
    body: str

def _get_bool_env(name: str, default: bool) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "y", "on"}

def _get_int_env(name: str, default: int) -> int:
    val = os.getenv(name)
    if val is None:
        return default
    try:
        return int(val)
    except ValueError:
        return default

async def send_email(payload: EmailRequest) -> None:
    host = os.getenv("SMTP_HOST")
    port = _get_int_env("SMTP_PORT", 587)
    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    from_addr = os.getenv("SMTP_FROM")

    use_starttls = _get_bool_env("SMTP_USE_STARTTLS", True)
    timeout_seconds = _get_int_env("SMTP_TIMEOUT_SECONDS", 20)

    missing = [
        name
        for name, value in {
            "SMTP_HOST": host,
            "SMTP_USERNAME": username,
            "SMTP_PASSWORD": password,
            "SMTP_FROM": from_addr,
        }.items()
        if not value
    ]
    if missing:
        raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")

    msg = EmailMessage()
    msg["From"] = from_addr
    msg["To"] = payload.to
    msg["Subject"] = payload.subject
    msg.set_content(payload.body)

    try:
        smtp = aiosmtplib.SMTP(
            hostname=host,
            port=port,
            timeout=timeout_seconds,
            start_tls=False,
        )
        await smtp.connect()

        if use_starttls:
            await smtp.starttls()

        await smtp.login(username, password)
        await smtp.send_message(msg)
        await smtp.quit()
    except Exception as e:
        raise RuntimeError(str(e)) from e


@app.get("/")
async def root():
    return {"status": "ok", "message": "FastAPI email sender is running"}

@app.post("/send-email")
async def send_email_endpoint(payload: EmailRequest):
    try:
        await send_email(payload)
        return {"sent": True}
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
