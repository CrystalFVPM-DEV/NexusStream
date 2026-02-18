import os
import secrets
from datetime import datetime, timedelta
from typing import Optional

from fastapi import FastAPI, Request, Depends, HTTPException, status, File, UploadFile, Response, Form
from fastapi.responses import RedirectResponse
from fastapi.security import OAuth2PasswordBearer
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from jose import JWTError, jwt
from passlib.context import CryptContext

from src.bot import MumbleBot
from src.watcher import start_watcher

app = FastAPI(title="NexusStream Engine")
public_dir = os.path.abspath("./public")

# JWT Configuration
# It's highly recommended to generate and set this securely in your environment (e.g., in .env)
# A default is provided for convenience, but it should be replaced with a strong, random key in production.
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "super-secret-default-key-please-change-me-in-production-12345")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 # 24 hours

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/login")

if not os.path.exists(public_dir):
    os.makedirs(public_dir)

app.mount("/download", StaticFiles(directory=public_dir), name="public")
templates = Jinja2Templates(directory="src/templates")

# Universal Notification Abstraction
class Notifier:
    def __init__(self):
        self.bot = None
        mumble_host = os.getenv("MUMBLE_HOST")
        if mumble_host and mumble_host != "localhost":
            try:
                self.bot = MumbleBot()
                self.bot.connect()
                print("Notifier: Mumble integration enabled.")
            except Exception as e:
                print(f"Notifier: Mumble integration disabled due to connection error: {e}")
        else:
            print("Notifier: Mumble integration not configured or host is 'localhost'.")


    def notify(self, message):
        # MumbleBot.is_connected() is an assumption, if it doesn't exist,
        # the bot might attempt to send message even if not connected.
        # Rely on the try-except in send_message for connection issues if no is_connected method.
        if self.bot:
            try:
                self.bot.send_message(message)
                print(f"Notifier: Message sent to Mumble: {message}")
            except Exception as e:
                print(f"Notifier: Error sending message to Mumble: {e}")
        else:
            print(f"Notifier: Mumble bot not available or not connected. Message not sent: {message}")

notifier = Notifier()

# Password Hashing
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

# JWT functions
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_admin_credentials():
    """Reads admin username and hashed password from .admin_credentials file."""
    if os.path.exists(".admin_credentials"):
        with open(".admin_credentials", "r") as f:
            line = f.read().strip()
            if ":" in line:
                username, hashed_password = line.split(":", 1)
                return username, hashed_password
    return None, None # Indicate no credentials found or invalid format

def verify_jwt_token(token: str) -> Optional[str]:
    """Decodes and verifies a JWT token, returns username if valid."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
        # In a real app, you might fetch user from DB here
        # For now, we just ensure the token's subject matches the stored admin
        stored_username, _ = get_admin_credentials()
        if username != stored_username:
            return None
        return username
    except JWTError:
        return None

async def get_current_admin_user_cookie(request: Request):
    token_cookie = request.cookies.get("access_token")
    if not token_cookie or not token_cookie.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_303_SEE_OTHER,
            detail="Not authenticated",
            headers={"Location": "/login"}
        )
    token = token_cookie.split(" ")[1]
    username = verify_jwt_token(token)
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_303_SEE_OTHER,
            detail="Not authenticated",
            headers={"Location": "/login"}
        )
    return username

@app.on_event("startup")
async def startup_event():
    def on_new_file(path):
        notifier.notify(f"Asset Deployed: {os.path.basename(path)}")

    start_watcher(public_dir, on_new_file)

@app.get("/")
async def dashboard(request: Request):
    admin_logged_in = False
    username = None
    token_cookie = request.cookies.get("access_token")
    if token_cookie and token_cookie.startswith("Bearer "):
        token = token_cookie.split(" ")[1]
        username = verify_jwt_token(token)
        if username:
            admin_logged_in = True

    files = sorted([f for f in os.listdir(public_dir) if os.path.isfile(os.path.join(public_dir, f))], reverse=True)
    return templates.TemplateResponse("dashboard.html", {"request": request, "files": files, "admin": admin_logged_in, "username": username})

@app.get("/login", response_model=None)
async def login_page(request: Request):
    # If already logged in, redirect to admin panel
    token_cookie = request.cookies.get("access_token")
    if token_cookie and token_cookie.startswith("Bearer "):
        token = token_cookie.split(" ")[1]
        if verify_jwt_token(token):
            return RedirectResponse(url="/admin", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/api/login")
async def login_for_access_token(
    request: Request,
    response: Response,
    username: str = Form(...),
    password: str = Form(...)
):
    stored_username, hashed_password = get_admin_credentials()
    if not stored_username or not hashed_password:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Admin credentials not configured. Please run 'nexus-setup.sh'.",
        )

    if not (username == stored_username and verify_password(password, hashed_password)):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": username}, expires_delta=access_token_expires
    )
    # Determine 'secure' attribute based on whether the request is HTTPS
    is_secure = request.url.is_secure # This checks if the request was made over HTTPS
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        max_age=int(access_token_expires.total_seconds()), # Ensure max_age is int
        expires=int(access_token_expires.total_seconds()), # Ensure expires is int
        samesite="Lax", # Or "Strict" for stricter security
        secure=is_secure, # Set secure flag based on request protocol
        path="/" # Ensure the cookie is set for the entire domain
    )
    return {"message": "Login successful"} # Return JSON success instead of redirect


@app.get("/api/logout")
async def logout(response: Response):
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(key="access_token")
    return response


@app.get("/admin")
async def admin_panel(request: Request, username: str = Depends(get_current_admin_user_cookie)):
    files = sorted([f for f in os.listdir(public_dir) if os.path.isfile(os.path.join(public_dir, f))], reverse=True)
    return templates.TemplateResponse("dashboard.html", {"request": request, "files": files, "admin": True, "username": username})

@app.post("/admin/upload")
async def upload_file(file: UploadFile = File(...), username: str = Depends(get_current_admin_user_cookie)):
    if not file:
        return RedirectResponse(url="/admin", status_code=303)
    file_path = os.path.join(public_dir, file.filename)
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())
    notifier.notify(f"New asset uploaded by {username}: {file.filename}")
    return RedirectResponse(url="/admin", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/admin/delete/{filename}")
async def delete_file(filename: str, username: str = Depends(get_current_admin_user_cookie)):
    file_path = os.path.join(public_dir, filename)
    if os.path.exists(file_path):
        os.remove(file_path)
        notifier.notify(f"Asset deleted by {username}: {filename}")
    return RedirectResponse(url="/admin", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/api/latest")
async def get_latest():
    files = [os.path.join(public_dir, f) for f in os.listdir(public_dir) if os.path.isfile(os.path.join(public_dir, f))]
    if not files:
        return {"error": "No files found"}
    latest_file = max(files, key=os.path.getctime)
    filename = os.path.basename(latest_file)
    return {
        "filename": filename,
        "url": f"/download/{filename}",
        "timestamp": os.path.getctime(latest_file)
    }
