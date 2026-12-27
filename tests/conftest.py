import os
import sqlite3
import tempfile
import sys
import types
import gc

import pytest

os.environ.setdefault("GROQ_API_KEY", "test-key")

rag_stub = types.ModuleType("rag_pipeline")
rag_stub.ask_kalam = lambda message: "stub RAG answer"
rag_stub.ask_kalam_avatar = lambda message, history=None: "stub avatar answer"
sys.modules.setdefault("rag_pipeline", rag_stub)

from app import app as flask_app


@pytest.fixture
def tmp_database(monkeypatch):
    handle = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    handle.close()
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{handle.name}")

    import app as app_module
    app_module.DATABASE_URL = os.environ["DATABASE_URL"]
    app_module.DB_PATH = app_module.get_db_path(app_module.DATABASE_URL)
    app_module.ensure_db()

    yield handle.name

    gc.collect()
    try:
        os.unlink(handle.name)
    except FileNotFoundError:
        pass


@pytest.fixture
def client(tmp_database):
    flask_app.config.update(TESTING=True, SECRET_KEY="test-secret")
    with flask_app.test_client() as test_client:
        yield test_client


@pytest.fixture
def authenticated_client(client):
    signup = client.post("/api/auth/signup", json={
        "full_name": "Test User",
        "email": "test@example.com",
        "password": "Password123",
        "confirm_password": "Password123",
    })
    assert signup.status_code == 201
    login = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "Password123",
    })
    assert login.status_code == 200
    return client
