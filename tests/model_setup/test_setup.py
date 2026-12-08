"""Offline tests: an HTML/error page must never replace a trained model."""
import hashlib
import importlib.util
import io
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location('setup_model', Path(__file__).resolve().parents[2] / 'ai_model/setup_model.py')
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class Download(io.BytesIO):
    def __init__(self, data, content_type='application/octet-stream'):
        super().__init__(data)
        self.headers = {'Content-Type': content_type}


def resource(data):
    return {'name': 'best_model.pth', 'url': 'https://drive.google.com/uc?id=example',
            'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def test_verified_download_and_idempotence(tmp_path):
    data = b'verified-test-content'
    dest = tmp_path / 'best_model.pth'
    setup.install_model(dest, resource(data), lambda *a, **k: Download(data))
    assert dest.read_bytes() == data
    def no_network(*a, **k):
        raise AssertionError('Already verified models must not download again')
    setup.install_model(dest, resource(data), no_network)
    assert list(tmp_path.iterdir()) == [dest]


@pytest.mark.parametrize('data, content_type', [
    (b'<html>Sign in</html>', 'text/html'),
    (b'bad-model', 'application/octet-stream'),
    (b'x' * 100, 'application/octet-stream'),
])
def test_invalid_download_never_overwrites_existing_file(tmp_path, data, content_type):
    dest = tmp_path / 'best_model.pth'
    dest.write_bytes(b'existing file')
    with pytest.raises(RuntimeError):
        setup.install_model(dest, resource(b'correct-model'), lambda *a, **k: Download(data, content_type))
    assert dest.read_bytes() == b'existing file'
    assert list(tmp_path.iterdir()) == [dest]
