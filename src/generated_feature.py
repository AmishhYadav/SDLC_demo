from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
import aiosqlite
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional

app = FastAPI(title="Dashboard Auth Service")

# OAuth2 scheme for password flow
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Database path
DB_PATH = "dashboard_auth.db"

# Pydantic models
class UserCreate(BaseModel):
    username: str
    password: str
    security_pin: str

class UserLogin(BaseModel):
    username: str
    password: str
    security_pin: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserResponse(BaseModel):
    username: str

# Helper functions
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return hash_password(plain_password) == hashed_password

def generate_token(username: str) -> str:
    return secrets.token_urlsafe(32)

# Database initialization
async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                security_pin TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        await db.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        await db.commit()

# Create default admin user if not exists
async def create_default_admin():
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute('SELECT COUNT(*) FROM users WHERE username = ?', ('admin',))
        count = await cursor.fetchone()
        if count[0] == 0:
            hashed_password = hash_password("Samsung@100.")
            await db.execute(
                'INSERT INTO users (username, password_hash, security_pin) VALUES (?, ?, ?)',
                ('admin', hashed_password, '123456')
            )
            await db.commit()

# Dependency to get current user from token
async def get_current_user(token: str = Depends(oauth2_scheme)) -> str:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'SELECT u.username FROM users u JOIN sessions s ON u.id = s.user_id WHERE s.token = ? AND s.expires_at > ?',
            (token, datetime.utcnow())
        )
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return row[0]

# Signup endpoint
@app.post("/signup", response_model=UserResponse, status_code=201)
async def signup(user: UserCreate):
    # Validate input
    if not user.username or not user.password or not user.security_pin:
        raise HTTPException(status_code=400, detail="All fields are required")
    
    # Hash password
    hashed_password = hash_password(user.password)
    
    # Insert into database
    async with aiosqlite.connect(DB_PATH) as db:
        try:
            await db.execute(
                'INSERT INTO users (username, password_hash, security_pin) VALUES (?, ?, ?)',
                (user.username, hashed_password, user.security_pin)
            )
            await db.commit()
        except aiosqlite.IntegrityError:
            raise HTTPException(status_code=409, detail="Username already exists")
    
    return UserResponse(username=user.username)

# Login endpoint
@app.post("/login", response_model=Token)
async def login(form_data: UserLogin):
    # Validate input
    if not form_data.username or not form_data.password or not form_data.security_pin:
        raise HTTPException(status_code=400, detail="All fields are required")
    
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'SELECT id, password_hash, security_pin FROM users WHERE username = ?',
            (form_data.username,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        user_id, stored_password_hash, stored_pin = row
        
        # Verify password and security pin
        if not verify_password(form_data.password, stored_password_hash):
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        if form_data.security_pin != stored_pin:
            raise HTTPException(
                status_code=401,
                detail="Invalid security pin",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Generate token
        token = generate_token(form_data.username)
        expires_at = datetime.utcnow() + timedelta(hours=24)
        
        # Store session
        await db.execute(
            'INSERT INTO sessions (user_id, token, expires_at) VALUES (?, ?, ?)',
            (user_id, token, expires_at)
        )
        await db.commit()
    
    return Token(access_token=token, token_type="bearer")

# Protected route - redirect to dashboard
@app.get("/dashboard", response_class=RedirectResponse)
async def dashboard(current_user: str = Depends(get_current_user)):
    # Redirect to existing dashboard (assuming it's at /)
    return RedirectResponse(url="/", status_code=302)

# Root endpoint - redirect to login if not authenticated
@app.get("/", response_class=RedirectResponse)
async def root():
    return RedirectResponse(url="/login")

# Login page (for UI)
@app.get("/login")
async def login_page():
    return {"message": "Login page - use POST /login with username, password, and security_pin"}

# Startup event to initialize database
@app.on_event("startup")
async def on_startup():
    await init_db()
    await create_default_admin()