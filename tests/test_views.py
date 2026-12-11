"""Tests for the website pages."""
import io
from http import HTTPStatus

import pytest

from yacut import views
from yacut.constants import DISK_UPLOAD_FAILED, INVALID_SHORT, SHORT_EXISTS
from yacut.models import URLMap
from yacut.utils import DiskUploadError

LONG_URL = 'https://www.python.org/doc/'


def test_index_page_opens(client):
    assert client.get('/').status_code == HTTPStatus.OK


def test_create_short_link_with_form(client):
    response = client.post(
        '/', data={'original_link': LONG_URL, 'custom_id': 'docs'}
    )

    assert response.status_code == HTTPStatus.OK
    assert 'http://localhost/docs' in response.text
    assert URLMap.get('docs').original == LONG_URL


def test_form_generates_short_link(client):
    client.post('/', data={'original_link': LONG_URL})
    assert URLMap.query.count() == 1


def test_form_rejects_taken_short_link(client, url_map):
    response = client.post(
        '/', data={'original_link': LONG_URL, 'custom_id': url_map.short}
    )

    assert SHORT_EXISTS in response.text
    assert URLMap.query.count() == 1


@pytest.mark.parametrize('custom_id', ['привет', 'a/b', 'a' * 17])
def test_form_rejects_invalid_short_link(client, custom_id):
    response = client.post(
        '/', data={'original_link': LONG_URL, 'custom_id': custom_id}
    )

    assert URLMap.query.count() == 0
    if len(custom_id) <= 16:
        assert INVALID_SHORT in response.text


def test_form_rejects_invalid_url(client):
    client.post('/', data={'original_link': 'not a link'})
    assert URLMap.query.count() == 0


def test_redirect(client, url_map):
    response = client.get(f'/{url_map.short}')

    assert response.status_code == HTTPStatus.FOUND
    assert response.location == url_map.original


def test_unknown_short_link_shows_404_page(client):
    response = client.get('/unknown')

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert 'Page not found' in response.text


def test_files_page_opens(client):
    assert client.get('/files').status_code == HTTPStatus.OK


def upload(client, *names):
    files = [(io.BytesIO(b'content'), name) for name in names]
    return client.post(
        '/files', data={'files': files}, content_type='multipart/form-data'
    )


def test_upload_files(app, client, monkeypatch):
    async def fake_upload(files_data, disk_token):
        return [f'https://disk.example/{name}' for name, _ in files_data]

    monkeypatch.setattr(views, 'upload_files_to_disk', fake_upload)
    response = upload(client, 'cat.png', 'notes.txt')

    assert response.status_code == HTTPStatus.OK
    assert 'cat.png' in response.text and 'notes.txt' in response.text
    originals = {url_map.original for url_map in URLMap.query.all()}
    assert originals == {
        'https://disk.example/cat.png', 'https://disk.example/notes.txt'
    }
    with app.test_request_context():
        for url_map in URLMap.query.all():
            assert url_map.get_short_link() in response.text


def test_upload_error_is_shown_to_user(client, monkeypatch):
    async def failing_upload(files_data, disk_token):
        raise DiskUploadError('Disk is down')

    monkeypatch.setattr(views, 'upload_files_to_disk', failing_upload)
    response = upload(client, 'cat.png')

    assert response.status_code == HTTPStatus.OK
    assert DISK_UPLOAD_FAILED in response.text
    assert URLMap.query.count() == 0
