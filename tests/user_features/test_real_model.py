"""Opt-in real-weight integration test; never substitutes a model stub."""
import os
from pathlib import Path
import pytest
from conftest import account

pytestmark = pytest.mark.skipif(os.getenv('WILDPEDIA_RUN_MODEL_SMOKE') != '1',
                                reason='Set WILDPEDIA_RUN_MODEL_SMOKE=1 to run the real trained model.')


def test_real_identification_and_private_history(environment):
    client, sessions, uploads = environment
    image = (Path(__file__).resolve().parents[2] / 'frontend/public/animals/lion.jpg').read_bytes()
    guest = client.post('/api/identify', files={'file': ('lion.jpg', image, 'image/jpeg')})
    assert guest.status_code == 200, guest.text
    result = guest.json()
    assert result['animal'] == 'lion' and result['species']['common_name'] == 'lion'
    assert 0 <= result['confidence'] <= 100 and 'scan_id' not in result
    assert list(uploads.iterdir()) == []
    headers, _ = account(client, 'real_model_test')
    identified = client.post('/api/identify', headers=headers,
                             files={'file': ('lion.jpg', image, 'image/jpeg')})
    assert identified.status_code == 200, identified.text
    saved = identified.json()
    assert 'scan_id' in saved and 'save_warning' not in saved
    history = client.get('/api/history', headers=headers).json()
    assert history[0]['scan_id'] == saved['scan_id']
    assert float(history[0]['confidence']) == round(saved['confidence'] / 100, 4)
    assert client.get(history[0]['image_url'], headers=headers).content == image
    assert client.get(history[0]['image_url']).status_code == 401
