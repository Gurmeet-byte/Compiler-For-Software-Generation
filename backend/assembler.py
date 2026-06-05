"""
Assembler: takes all agent outputs and produces a complete project file tree
that can be zipped and downloaded.
"""
import os
import json
import zipfile
import io


# ── backend file templates ────────────────────────────────────────────────────

BACKEND_MAIN = '''from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
import jwt
import bcrypt

from database import get_db, engine, Base
import models

Base.metadata.create_all(bind=engine)

app = FastAPI(title="{app_name}", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({{"exp": expire}})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        user = db.query(models.User).filter(models.User.id == int(user_id)).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")


@app.get("/")
def root():
    return {{"status": "running", "app": "{app_name}"}}


@app.post("/api/auth/register")
def register(payload: dict, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == payload["email"]).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed = bcrypt.hashpw(payload["password"].encode(), bcrypt.gensalt()).decode()
    user = models.User(email=payload["email"], hashed_password=hashed, role="user")
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token({{"sub": str(user.id)}})
    return {{"access_token": token, "token_type": "bearer"}}


@app.post("/api/auth/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not bcrypt.checkpw(form_data.password.encode(), user.hashed_password.encode()):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({{"sub": str(user.id)}})
    return {{"access_token": token, "token_type": "bearer"}}


@app.get("/api/auth/me")
def me(current_user=Depends(get_current_user)):
    return {{"id": current_user.id, "email": current_user.email, "role": current_user.role}}
'''

BACKEND_DATABASE = '''from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
'''

BACKEND_REQUIREMENTS = '''fastapi==0.115.0
uvicorn==0.30.6
sqlalchemy==2.0.35
pyjwt==2.9.0
bcrypt==4.2.0
python-multipart==0.0.12
python-dotenv==1.0.1
'''

BACKEND_ENV = '''DATABASE_URL=sqlite:///./app.db
SECRET_KEY=change-this-to-a-random-secret
'''

# ── frontend file templates ──────────────────────────────────────────────────

FRONTEND_PACKAGE_JSON = '''{
  "name": "{app_name_slug}",
  "version": "1.0.0",
  "private": true,
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "react-router-dom": "^6.26.2",
    "axios": "^1.7.7"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.2",
    "autoprefixer": "^10.4.20",
    "postcss": "^8.4.47",
    "tailwindcss": "^3.4.13",
    "vite": "^5.4.8"
  },
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  }
}
'''

FRONTEND_VITE_CONFIG = '''import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://localhost:8000'
    }
  }
})
'''

FRONTEND_TAILWIND_CONFIG = '''/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: { extend: {} },
  plugins: [],
}
'''

FRONTEND_POSTCSS_CONFIG = '''export default {
  plugins: { tailwindcss: {}, autoprefixer: {} },
}
'''

FRONTEND_INDEX_HTML = '''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{app_name}</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
'''

FRONTEND_MAIN_JSX = '''import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
'''

FRONTEND_INDEX_CSS = '''@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background-color: #f8fafc;
}
'''

FRONTEND_AUTH_CONTEXT = '''import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      axios.get('/api/auth/me')
        .then(res => setUser(res.data))
        .catch(() => localStorage.removeItem('token'))
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (email, password) => {
    const params = new URLSearchParams();
    params.append('username', email);
    params.append('password', password);
    const res = await axios.post('/api/auth/login', params);
    const { access_token } = res.data;
    localStorage.setItem('token', access_token);
    axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;
    const me = await axios.get('/api/auth/me');
    setUser(me.data);
  };

  const logout = () => {
    localStorage.removeItem('token');
    delete axios.defaults.headers.common['Authorization'];
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
'''

FRONTEND_LOGIN_PAGE = '''import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await login(email, password);
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="bg-white rounded-2xl shadow-xl p-8 w-full max-w-md">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Welcome back</h1>
        <p className="text-gray-500 mb-6">Sign in to your account</p>
        {error && <div className="bg-red-50 text-red-600 rounded-lg p-3 mb-4 text-sm">{error}</div>}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
            <input
              type="email" value={email} onChange={e => setEmail(e.target.value)}
              required className="w-full border border-gray-300 rounded-lg px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="you@example.com"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
            <input
              type="password" value={password} onChange={e => setPassword(e.target.value)}
              required className="w-full border border-gray-300 rounded-lg px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="••••••••"
            />
          </div>
          <button
            type="submit" disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2.5 rounded-lg transition disabled:opacity-50"
          >
            {loading ? 'Signing in...' : 'Sign in'}
          </button>
        </form>
        <p className="text-center text-gray-500 mt-4 text-sm">
          Don't have an account? <Link to="/register" className="text-blue-600 hover:underline">Register</Link>
        </p>
      </div>
    </div>
  );
}
'''

FRONTEND_REGISTER_PAGE = '''import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import axios from 'axios';

export default function Register() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await axios.post('/api/auth/register', { email, password });
      navigate('/login');
    } catch (err) {
      setError(err.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="bg-white rounded-2xl shadow-xl p-8 w-full max-w-md">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Create account</h1>
        <p className="text-gray-500 mb-6">Get started for free</p>
        {error && <div className="bg-red-50 text-red-600 rounded-lg p-3 mb-4 text-sm">{error}</div>}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
            <input
              type="email" value={email} onChange={e => setEmail(e.target.value)}
              required className="w-full border border-gray-300 rounded-lg px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="you@example.com"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
            <input
              type="password" value={password} onChange={e => setPassword(e.target.value)}
              required className="w-full border border-gray-300 rounded-lg px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="••••••••"
            />
          </div>
          <button
            type="submit" disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2.5 rounded-lg transition disabled:opacity-50"
          >
            {loading ? 'Creating account...' : 'Create account'}
          </button>
        </form>
        <p className="text-center text-gray-500 mt-4 text-sm">
          Already have an account? <Link to="/login" className="text-blue-600 hover:underline">Sign in</Link>
        </p>
      </div>
    </div>
  );
}
'''


def build_project_zip(generation_result: dict) -> bytes:
    """
    Takes the full generation result and assembles a zip of the complete project.
    Returns the zip file as bytes.
    """
    intent = generation_result.get("intent", {})
    architecture = generation_result.get("architecture", {})
    schema = generation_result.get("schema", {})
    api_spec = generation_result.get("api", {})
    auth_config = generation_result.get("auth", {})
    db_code = generation_result.get("database_code", {})
    ui_code = generation_result.get("ui", {})

    app_name = intent.get("app_name", "MyApp")
    app_name_slug = app_name.lower().replace(" ", "-")

    buf = io.BytesIO()

    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:

        # ── backend ──────────────────────────────────────────────────────────
        zf.writestr(
            f"{app_name_slug}/backend/main.py",
            BACKEND_MAIN.format(app_name=app_name)
        )
        zf.writestr(f"{app_name_slug}/backend/database.py", BACKEND_DATABASE)
        zf.writestr(f"{app_name_slug}/backend/requirements.txt", BACKEND_REQUIREMENTS)
        zf.writestr(f"{app_name_slug}/backend/.env.example", BACKEND_ENV)

        # Generated SQLAlchemy models
        models_code = db_code.get("models_code", "# No models generated")
        zf.writestr(f"{app_name_slug}/backend/models.py", models_code)

        # Migration SQL
        migration_sql = db_code.get("migration_sql", "-- No migration generated")
        zf.writestr(f"{app_name_slug}/backend/migration.sql", migration_sql)

        # API spec as JSON for reference
        zf.writestr(
            f"{app_name_slug}/backend/api_spec.json",
            json.dumps(api_spec, indent=2)
        )

        # Auth config as JSON for reference
        zf.writestr(
            f"{app_name_slug}/backend/auth_config.json",
            json.dumps(auth_config, indent=2)
        )

        # Full generation metadata
        zf.writestr(
            f"{app_name_slug}/generation_result.json",
            json.dumps(generation_result, indent=2)
        )

        # ── frontend ─────────────────────────────────────────────────────────
        zf.writestr(
            f"{app_name_slug}/frontend/package.json",
            FRONTEND_PACKAGE_JSON.format(app_name_slug=app_name_slug)
        )
        zf.writestr(f"{app_name_slug}/frontend/vite.config.js", FRONTEND_VITE_CONFIG)
        zf.writestr(f"{app_name_slug}/frontend/tailwind.config.js", FRONTEND_TAILWIND_CONFIG)
        zf.writestr(f"{app_name_slug}/frontend/postcss.config.js", FRONTEND_POSTCSS_CONFIG)
        zf.writestr(
            f"{app_name_slug}/frontend/index.html",
            FRONTEND_INDEX_HTML.format(app_name=app_name)
        )
        zf.writestr(f"{app_name_slug}/frontend/src/main.jsx", FRONTEND_MAIN_JSX)
        zf.writestr(f"{app_name_slug}/frontend/src/index.css", FRONTEND_INDEX_CSS)
        zf.writestr(f"{app_name_slug}/frontend/src/context/AuthContext.jsx", FRONTEND_AUTH_CONTEXT)
        zf.writestr(f"{app_name_slug}/frontend/src/pages/Login.jsx", FRONTEND_LOGIN_PAGE)
        zf.writestr(f"{app_name_slug}/frontend/src/pages/Register.jsx", FRONTEND_REGISTER_PAGE)

        # Generated UI components
        components = ui_code.get("components", [])
        for component in components:
            filename = component.get("filename", f"{component.get('name', 'Component')}.jsx")
            code = component.get("code", "")
            zf.writestr(f"{app_name_slug}/frontend/src/pages/{filename}", code)

        # App router
        app_router = ui_code.get("app_router", _default_app_router(architecture))
        zf.writestr(f"{app_name_slug}/frontend/src/App.jsx", app_router)

        # README
        zf.writestr(
            f"{app_name_slug}/README.md",
            _build_readme(app_name, architecture, api_spec)
        )

    buf.seek(0)
    return buf.read()


def _default_app_router(architecture: dict) -> str:
    pages = architecture.get("pages", [])
    imports = "\n".join(
        f"import {p} from './pages/{p}';" for p in pages
    )
    routes = "\n".join(
        f'          <Route path="/{p.lower()}" element={{<{p} />}} />' for p in pages
    )
    return f"""import React from 'react';
import {{ BrowserRouter, Routes, Route, Navigate }} from 'react-router-dom';
import {{ AuthProvider }} from './context/AuthContext';
import Login from './pages/Login';
import Register from './pages/Register';
{imports}

export default function App() {{
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={{<Navigate to="/login" />}} />
          <Route path="/login" element={{<Login />}} />
          <Route path="/register" element={{<Register />}} />
{routes}
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}}
"""


def _build_readme(app_name: str, architecture: dict, api_spec: dict) -> str:
    pages = architecture.get("pages", [])
    entities = architecture.get("entities", [])
    endpoints = api_spec.get("endpoints", [])

    endpoint_list = "\n".join(
        f"- `{e['method']} {e['path']}` — {e.get('description', '')}"
        for e in endpoints[:20]
    )

    return f"""# {app_name}

Generated by AppGenerator.

## Project Structure

```
{app_name.lower().replace(' ', '-')}/
├── backend/          # FastAPI backend
│   ├── main.py       # App entry point + auth routes
│   ├── models.py     # SQLAlchemy ORM models
│   ├── database.py   # DB connection
│   └── requirements.txt
└── frontend/         # React + Vite + Tailwind frontend
    └── src/
        ├── pages/    # Page components
        └── context/  # Auth context
```

## Pages
{chr(10).join(f'- {p}' for p in pages)}

## Entities
{chr(10).join(f'- {e}' for e in entities)}

## API Endpoints
{endpoint_list}

## Running Locally

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```
"""
