import os
import httpx
from dotenv import load_dotenv

load_dotenv()
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY", "change-me-in-prod"))

CLIENT_ID = os.getenv("STRAVA_CLIENT_ID")
CLIENT_SECRET = os.getenv("STRAVA_CLIENT_SECRET")
REDIRECT_URI = os.getenv("STRAVA_REDIRECT_URI")  # e.g. https://yourdomain.com/auth/callback


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    token = request.session.get("access_token")
    if not token:
        return '<a href="/auth/strava">Connect with Strava</a>'

    async with httpx.AsyncClient() as client:
        resp = await client.get(
            "https://www.strava.com/api/v3/athlete/activities",
            headers={"Authorization": f"Bearer {token}"},
            params={"per_page": 1},
        )

    if resp.status_code != 200:
        request.session.clear()
        return RedirectResponse("/")

    activities = resp.json()
    if not activities:
        return '<p>No activities found.</p><a href="/auth/logout">Logout</a>'

    a = activities[0]
    distance_km = f"{a.get('distance', 0) / 1000:.2f} km" if a.get("distance") else "N/A"
    duration_min = f"{a['moving_time'] // 60} min"

    return f"""
    <h2>{a['name']}</h2>
    <p>Type: {a['sport_type']}</p>
    <p>Date: {a['start_date_local']}</p>
    <p>Distance: {distance_km}</p>
    <p>Duration: {duration_min}</p>
    <br><a href="/auth/logout">Logout</a>
    """


@app.get("/auth/strava")
async def strava_auth():
    url = (
        f"https://www.strava.com/oauth/authorize"
        f"?client_id={CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&response_type=code"
        f"&scope=activity:read_all"
    )
    return RedirectResponse(url)


@app.get("/auth/callback")
async def strava_callback(request: Request, code: str):
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "https://www.strava.com/oauth/token",
            data={
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET,
                "code": code,
                "grant_type": "authorization_code",
            },
        )

    data = resp.json()
    if "access_token" not in data:
        return HTMLResponse(f"Auth failed: {data.get('message', 'unknown error')}", status_code=400)

    request.session["access_token"] = data["access_token"]
    return RedirectResponse("/")


@app.get("/auth/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/")
