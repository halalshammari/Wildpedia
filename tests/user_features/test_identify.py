"""POST /api/identify with a stubbed model (no PyTorch or weights needed).

Uses the same disposable-PostgreSQL fixture as test_features.py.
"""
import io

import pytest
from PIL import Image
from sqlalchemy import text

import classification.router as cr
from conftest import account

RECOGNIZED = {'animal': 'lion', 'confidence': 93.27, 'recognized': True, 'status': 'recognized'}
LOW = {'animal': None, 'confidence': 41.5, 'recognized': False, 'status': 'low_confidence'}


def picture(fmt='JPEG'):
    out = io.BytesIO()
    Image.new('RGB', (40, 40), 'green').save(out, fmt)
    return out.getvalue()


def use_model(monkeypatch, result=None, error=None):
    class Stub:
        def predict(self, image):
            return dict(result)

    def get():
        if error:
            raise error
        return Stub()
    monkeypatch.setattr(cr, 'get_classifier', get)


def identify(client, data, headers=None):
    return client.post('/api/identify', files={'file': ('scan', data, 'application/octet-stream')}, headers=headers or {})


def rows(sessions):
    with sessions() as db:
        return db.execute(text('SELECT status, species_id, confidence, image_ref FROM scan_history')).all()


def test_guest_gets_result_and_nothing_is_stored(environment, monkeypatch):
    client, sessions, folder = environment
    use_model(monkeypatch, RECOGNIZED)
    response = identify(client, picture())
    assert response.status_code == 200
    body = response.json()
    assert body['species']['common_name'] == 'lion' and 'scan_id' not in body
    assert rows(sessions) == [] and list(folder.iterdir()) == []


def test_logged_in_scan_is_recorded_with_fractional_confidence(environment, monkeypatch):
    client, sessions, folder = environment
    use_model(monkeypatch, RECOGNIZED)
    headers, _ = account(client)
    data = picture('PNG')
    body = identify(client, data, headers).json()
    (status, species_id, confidence, image_ref), = rows(sessions)
    assert status == 'recognized' and species_id is not None and image_ref.endswith('.png')
    assert float(confidence) == 0.9327  # model reports 93.27 %, the database stores 0-1
    assert [p.name for p in folder.iterdir()] == [image_ref]
    history = client.get('/api/history', headers=headers).json()
    assert history[0]['scan_id'] == body['scan_id'] and float(history[0]['confidence']) == 0.9327
    assert client.get(f"/api/history/{body['scan_id']}/image", headers=headers).content == data


def test_low_confidence_is_saved_without_species(environment, monkeypatch):
    client, sessions, _ = environment
    use_model(monkeypatch, LOW)
    headers, _ = account(client)
    body = identify(client, picture(), headers).json()
    assert body['species'] is None and body['recognized'] is False
    (status, species_id, confidence, _), = rows(sessions)
    assert (status, species_id, float(confidence)) == ('low_confidence', None, 0.415)


def test_save_failure_keeps_the_result_and_removes_the_image(environment, monkeypatch):
    client, sessions, folder = environment
    use_model(monkeypatch, RECOGNIZED)
    headers, _ = account(client)

    def broken(*args, **kwargs):
        raise RuntimeError('database unavailable')
    monkeypatch.setattr(cr, 'record_scan', broken)
    response = identify(client, picture(), headers)
    body = response.json()
    assert response.status_code == 200 and body['species']['common_name'] == 'lion'
    assert 'could not be saved' in body['save_warning'] and 'scan_id' not in body
    assert rows(sessions) == [] and list(folder.iterdir()) == []


@pytest.mark.parametrize('data, expected', [
    (b'', 400), (b'not an image', 400),
    (b'\xff' * (10 * 1024 * 1024 + 1), 413),
])
def test_invalid_uploads(environment, monkeypatch, data, expected):
    client, _, _ = environment
    use_model(monkeypatch, RECOGNIZED)
    assert identify(client, data).status_code == expected


@pytest.mark.parametrize('fmt', ['WEBP', 'GIF'])
def test_only_jpeg_and_png_are_accepted(environment, monkeypatch, fmt):
    client, _, _ = environment
    use_model(monkeypatch, RECOGNIZED)
    assert identify(client, picture(fmt)).status_code == 415


def test_model_failure_is_503_and_other_features_keep_working(environment, monkeypatch):
    client, sessions, folder = environment
    use_model(monkeypatch, error=FileNotFoundError('best_model.pth'))
    headers, _ = account(client)
    response = identify(client, picture(), headers)
    assert response.status_code == 503 and 'best_model' not in response.text
    assert rows(sessions) == [] and list(folder.iterdir()) == []
    assert client.get('/api/species').status_code == 200
    assert client.get('/api/auth/me', headers=headers).status_code == 200


def test_invalid_token_is_rejected(environment, monkeypatch):
    client, _, _ = environment
    use_model(monkeypatch, RECOGNIZED)
    assert identify(client, picture(), {'Authorization': 'Bearer nonsense'}).status_code == 401


@pytest.mark.parametrize('value, expected', [(None, 0.6), ('0.8', 0.8), ('abc', 0.6), ('2', 0.6), ('', 0.6)])
def test_confidence_threshold_setting(monkeypatch, value, expected):
    if value is None:
        monkeypatch.delenv('CONFIDENCE_THRESHOLD', raising=False)
    else:
        monkeypatch.setenv('CONFIDENCE_THRESHOLD', value)
    assert cr.confidence_threshold() == expected


def test_missing_checkpoint_returns_503_with_other_features_available(environment, monkeypatch):
    import ai_model.setup_model as setup
    client, _, folder = environment
    monkeypatch.setattr(setup, 'MODEL_DIR', folder)
    # Keep a valid manifest lookup while pointing the model location at an empty directory.
    resource = {'name': 'best_model.pth', 'bytes': 10, 'sha256': '0' * 64}
    monkeypatch.setattr(setup, 'model_resource', lambda: resource)
    cr.get_classifier.cache_clear()
    try:
        response = identify(client, picture())
        assert response.status_code == 503
        assert 'temporarily unavailable' in response.json()['detail']
        assert client.get('/api/species').status_code == 200
    finally:
        cr.get_classifier.cache_clear()


def test_missing_species_explains_why_history_was_not_saved(environment, monkeypatch):
    client, sessions, folder = environment
    use_model(monkeypatch, dict(RECOGNIZED, animal='unmapped_model_label'))
    headers, _ = account(client)
    response = identify(client, picture(), headers)
    assert response.status_code == 200
    assert 'could not be saved' in response.json()['save_warning']
    assert rows(sessions) == [] and list(folder.iterdir()) == []
