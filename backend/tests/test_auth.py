import os
os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")
os.environ.setdefault("SECRET_KEY", "test-secret")
from app.database import init_db
init_db()
from fastapi.testclient import TestClient
from app.main import app

def test_health():
    with TestClient(app) as client:
        r = client.get("/api/health")
        assert r.status_code == 200
        assert r.json()["app"] == "RYDER-CALLIX"

def test_register_and_login():
    with TestClient(app) as client:
        import uuid
        email = f"user-{uuid.uuid4().hex[:8]}@example.com"
        r = client.post("/api/auth/register", json={"email":email,"full_name":"A","password":"secret12"})
        assert r.status_code == 200
        tok = r.json()["access_token"]
        r2 = client.get("/api/auth/me", headers={"Authorization":"Bearer "+tok})
        assert r2.status_code == 200
        assert r2.json()["email"] == email