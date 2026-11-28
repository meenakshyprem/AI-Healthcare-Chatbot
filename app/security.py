import os
import time
from dotenv import load_dotenv
from fastapi import Header, HTTPException, Request

load_dotenv()

calls = {}  # ip -> list of request times


def check_api_key(x_api_key: str = Header(None)):
    key = os.getenv("APP_API_KEY")
    if not key or x_api_key != key:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


def rate_limit(request: Request):
    ip = request.client.host
    now = time.time()
    recent = [t for t in calls.get(ip, []) if now - t < 60]
    if len(recent) >= 60:
        raise HTTPException(status_code=429, detail="Too many requests. Try again in a minute.")
    recent.append(now)
    calls[ip] = recent