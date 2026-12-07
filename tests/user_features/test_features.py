from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
import pytest
from sqlalchemy import text
from conftest import account
from authentication.security import password_hasher, secret_key
from scan_history.service import record_scan


def species(client):
    return client.get('/api/species').json()[0]['species_id']


def test_registration_hash_uniqueness_and_login(environment):
    client, sessions, _ = environment
    headers, user = account(client)
    with sessions() as db:
        stored = db.execute(text('SELECT password_hash FROM users')).scalar_one()
        assert stored != 'Wildpedia42!' and password_hasher.verify('Wildpedia42!', stored)
    assert 'password' not in str(user)
    assert client.get('/api/auth/me', headers=headers).json()['username'] == 'hala'
    for username, email in [('hala', 'other@example.com'), ('other', 'HALA@example.com')]:
        assert client.post('/api/auth/register', json={'username': username, 'email': email, 'password': 'Wildpedia42!'}).status_code == 409


@pytest.mark.parametrize('change', [{'password': 'short1'}, {'password': 'abcdefgh'}, {'password': '12345678'}, {'email': 'invalid'}, {'username': '  '}, {'password': 'a1' * 65}])
def test_invalid_registration_creates_no_account_and_does_not_echo_password(environment, change):
    client, sessions, _ = environment
    data = {'username': 'hala', 'email': 'hala@example.com', 'password': 'Wildpedia42!'} | change
    result = client.post('/api/auth/register', json=data)
    assert result.status_code == 422
    assert data['password'] not in result.text
    with sessions() as db:
        assert db.execute(text('SELECT COUNT(*) FROM users')).scalar_one() == 0


def test_login_generic_error_lockout_and_recovery(environment):
    client, sessions, _ = environment
    account(client)
    wrong = {'username': 'hala', 'password': 'incorrect'}
    unknown = client.post('/api/auth/login', json=wrong | {'username': 'nobody'})
    first = client.post('/api/auth/login', json=wrong)
    assert first.status_code == 401 and first.json() == unknown.json()
    for _ in range(3):
        assert client.post('/api/auth/login', json=wrong).status_code == 401
    assert client.post('/api/auth/login', json=wrong).status_code == 429
    assert client.post('/api/auth/login', json=wrong | {'password': 'Wildpedia42!'}).status_code == 429
    with sessions.begin() as db:
        db.execute(text("UPDATE users SET locked_until = NOW() - INTERVAL '1 minute'"))
    assert client.post('/api/auth/login', json=wrong | {'password': 'Wildpedia42!'}).status_code == 200
    with sessions() as db:
        row = db.execute(text('SELECT failed_attempts, locked_until FROM users')).one()
        assert row == (0, None)


def test_concurrent_failed_attempts_are_counted(environment):
    client, sessions, _ = environment
    account(client)
    with ThreadPoolExecutor(max_workers=5) as pool:
        statuses = list(pool.map(lambda _: client.post('/api/auth/login', json={'username': 'hala', 'password': 'wrong'}).status_code, range(5)))
    assert sorted(statuses) == [401, 401, 401, 401, 429]
    with sessions() as db:
        assert db.execute(text('SELECT failed_attempts FROM users')).scalar_one() == 5


def test_logout_revokes_only_current_session(environment):
    client, _, _ = environment
    headers, _ = account(client)
    second = client.post('/api/auth/login', json={'username': 'hala', 'password': 'Wildpedia42!'}).json()
    assert client.post('/api/auth/logout', headers=headers).status_code == 204
    assert client.get('/api/favorites', headers=headers).status_code == 401
    assert client.get('/api/favorites', headers={'Authorization': 'Bearer ' + second['access_token']}).status_code == 200


@pytest.mark.parametrize('column', ['last_activity_at', 'expires_at'])
def test_expired_sessions_rejected(environment, column):
    client, sessions, _ = environment
    headers, _ = account(client)
    with sessions.begin() as db:
        db.execute(text(f"UPDATE sessions SET {column} = NOW() - INTERVAL '61 minutes'"))
    assert client.get('/api/history', headers=headers).status_code == 401


def test_activity_extends_idle_window(environment):
    client, sessions, _ = environment
    headers, _ = account(client)
    with sessions.begin() as db:
        db.execute(text("UPDATE sessions SET last_activity_at = NOW() - INTERVAL '59 minutes'"))
    assert client.get('/api/species', headers=headers).status_code == 200
    with sessions() as db:
        assert db.execute(text("SELECT last_activity_at > NOW() - INTERVAL '1 minute' FROM sessions")).scalar_one()


def test_guest_and_invalid_token_protection(environment):
    client, _, _ = environment
    for path in ['/api/favorites', '/api/history', '/api/auth/me']:
        assert client.get(path).status_code == 401
        assert client.get(path, headers={'Authorization': 'Bearer invalid'}).status_code == 401
    assert client.get('/api/species').status_code == 200
    headers, _ = account(client)
    token = headers['Authorization'].split()[1]
    claims = jwt.decode(token, secret_key(), algorithms=['HS256'], audience='wildpedia-web')
    claims['exp'] = datetime.now(timezone.utc) - timedelta(seconds=1)
    expired = jwt.encode(claims, secret_key(), algorithm='HS256')
    assert client.get('/api/favorites', headers={'Authorization': 'Bearer ' + expired}).status_code == 401
    assert client.get('/api/favorites', headers={'Authorization': 'Bearer ' + token + 'tampered'}).status_code == 401


def test_favorites_concurrent_duplicates_and_ownership(environment):
    client, sessions, _ = environment
    first, _ = account(client)
    second, _ = account(client, 'ola')
    animal = species(client)
    assert client.get('/api/favorites', headers=first).json() == []
    with ThreadPoolExecutor(max_workers=4) as pool:
        statuses = list(pool.map(lambda _: client.post('/api/favorites', headers=first, json={'species_id': animal}).status_code, range(4)))
    assert statuses == [200] * 4
    assert len(client.get('/api/favorites', headers=first).json()) == 1
    assert client.get('/api/favorites', headers=second).json() == []
    assert client.delete('/api/favorites/' + animal, headers=second).status_code == 204
    with sessions() as db:
        assert db.execute(text('SELECT COUNT(*) FROM favorites')).scalar_one() == 1
    assert client.delete('/api/favorites/' + animal, headers=first).status_code == 204
    assert client.get('/api/favorites', headers=first).json() == []
    assert client.post('/api/favorites', headers=first, json={'species_id': str(uuid4())}).status_code == 404
    assert client.post('/api/favorites', headers=first, json={'species_id': 'bad'}).status_code == 422


def test_history_recording_order_owner_and_private_image(environment):
    client, sessions, uploads = environment
    headers, user = account(client)
    other, _ = account(client, 'ola')
    animal = species(client)
    name = str(uuid4()) + '.png'
    # Small valid PNG, stored as a private server-side upload.
    from PIL import Image
    Image.new('RGB', (2, 2), 'green').save(uploads / name)
    assert client.get('/api/history', headers=headers).json() == []
    with sessions.begin() as db:
        scan = record_scan(db, user=user, image_ref=name, species_id=animal, confidence=.91, status='recognized')
        assert record_scan(db, user=None, image_ref=name, species_id=animal, confidence=.91, status='recognized') is None
    with sessions.begin() as db:
        newer = record_scan(db, user=user, image_ref=name, species_id=None, confidence=.2, status='low_confidence')
    results = client.get('/api/history', headers=headers).json()
    assert [item['scan_id'] for item in results] == [str(newer), str(scan)]
    assert 'image_ref' not in results[0]
    assert client.get('/api/history?limit=1&offset=1', headers=headers).json()[0]['scan_id'] == str(scan)
    detail = client.get(f'/api/history/{scan}', headers=headers)
    assert detail.status_code == 200 and detail.json()['species_id'] == animal
    assert client.get('/api/history', headers=other).json() == []
    assert client.get(f'/api/history/{scan}', headers=other).status_code == 404
    assert client.get(f'/api/history/{scan}/image', headers=other).status_code == 404
    assert client.get(f'/api/history/{scan}/image').status_code == 401
    image = client.get(f'/api/history/{scan}/image', headers=headers)
    assert image.status_code == 200 and image.content == (uploads / name).read_bytes()
    assert image.headers['cache-control'] == 'no-store'
    assert client.post('/api/history', headers=headers, json={}).status_code == 405
    with sessions.begin() as db:
        db.execute(text('UPDATE scan_history SET image_ref = :path WHERE scan_id = :id'), {'path': '../secret.png', 'id': scan})
    assert client.get(f'/api/history/{scan}/image', headers=headers).status_code == 404


def test_history_atomicity_and_result_validation(environment):
    client, sessions, _ = environment
    _, user = account(client)
    name = str(uuid4()) + '.png'
    with sessions() as db:
        record_scan(db, user=user, image_ref=name, species_id=None, confidence=.2, status='low_confidence')
        db.rollback()
        assert db.execute(text('SELECT COUNT(*) FROM scan_history')).scalar_one() == 0
        for args in [dict(image_ref='../secret.png'), dict(status='recognized'), dict(confidence=float('nan')), dict(confidence=2)]:
            with pytest.raises(ValueError):
                record_scan(db, **({'user': user, 'image_ref': name, 'species_id': None, 'confidence': .2, 'status': 'low_confidence'} | args))
