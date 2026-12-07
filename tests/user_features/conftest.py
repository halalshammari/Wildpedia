"""Run only against an explicitly supplied disposable PostgreSQL database."""
import os
import secrets
import sys
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))
os.environ.setdefault('JWT_SECRET', secrets.token_urlsafe(48))
from main import app  # noqa: E402
from database import get_db  # noqa: E402


@pytest.fixture
def environment(tmp_path, monkeypatch):
    url = os.getenv('WILDPEDIA_TEST_DATABASE_URL')
    if not url:
        pytest.skip('Set WILDPEDIA_TEST_DATABASE_URL to a disposable PostgreSQL database.')
    admin = create_engine(url)
    schema = 'student3_' + uuid4().hex
    with admin.begin() as conn:
        conn.execute(text(f'CREATE SCHEMA {schema}'))
    engine = create_engine(url, connect_args={'options': f'-csearch_path={schema}'})
    connection = engine.raw_connection()
    try:
        with connection.cursor() as cur:
            for filename in ('schema.sql', 'schema_update.sql', 'seed_species.sql', 'update_conservation.sql'):
                cur.execute((ROOT / 'database' / filename).read_text())
        connection.commit()
    finally:
        connection.close()
    sessions = sessionmaker(bind=engine)
    def override_db():
        with sessions() as db:
            yield db
    app.dependency_overrides[get_db] = override_db
    monkeypatch.setenv('PRIVATE_UPLOAD_DIR', str(tmp_path))
    try:
        with TestClient(app) as client:
            yield client, sessions, tmp_path
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
        with admin.begin() as conn:
            conn.execute(text(f'DROP SCHEMA {schema} CASCADE'))
        admin.dispose()


def account(client, name='hala'):
    response = client.post('/api/auth/register', json={
        'username': name, 'email': name + '@example.com', 'password': 'Wildpedia42!',
    })
    assert response.status_code == 201, response.text
    response = client.post('/api/auth/login', json={'username': name, 'password': 'Wildpedia42!'})
    assert response.status_code == 200, response.text
    data = response.json()
    return {'Authorization': 'Bearer ' + data['access_token']}, data['user']
