"""Tests for the REST API."""
from http import HTTPStatus

import pytest

from yacut.constants import (
    GENERATED_SHORT_LENGTH, INVALID_SHORT, INVALID_URL, NO_REQUEST_BODY,
    SHORT_EXISTS, SHORT_NOT_FOUND, URL_REQUIRED, URL_TOO_LONG
)
from yacut.models import URLMap

CREATE_URL = '/api/id/'
LONG_URL = 'https://www.python.org/doc/'


def test_create_with_custom_id(client):
    response = client.post(
        CREATE_URL, json={'url': LONG_URL, 'custom_id': 'py'}
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.get_json() == {
        'url': LONG_URL, 'short_link': 'http://localhost/py'
    }
    assert URLMap.get('py').original == LONG_URL


@pytest.mark.parametrize('custom_id', [None, ''])
def test_create_generates_short_id(client, custom_id):
    response = client.post(
        CREATE_URL, json={'url': LONG_URL, 'custom_id': custom_id}
    )

    assert response.status_code == HTTPStatus.CREATED
    short = response.get_json()['short_link'].rsplit('/', 1)[-1]
    assert len(short) == GENERATED_SHORT_LENGTH
    assert URLMap.get(short) is not None


def test_empty_body(client):
    response = client.post(CREATE_URL)

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.get_json() == {'message': NO_REQUEST_BODY}


def test_url_is_required(client):
    response = client.post(CREATE_URL, json={'custom_id': 'py'})

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.get_json() == {'message': URL_REQUIRED}


@pytest.mark.parametrize('url', ['', 'python.org', 'ftp://python.org', 42])
def test_invalid_url(client, url):
    response = client.post(CREATE_URL, json={'url': url})

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.get_json() == {'message': INVALID_URL}


def test_too_long_url(client):
    response = client.post(
        CREATE_URL, json={'url': LONG_URL + 'x' * 2048}
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.get_json() == {'message': URL_TOO_LONG}


def test_long_yandex_disk_style_url_is_accepted(client):
    response = client.post(CREATE_URL, json={'url': LONG_URL + 'x' * 1500})
    assert response.status_code == HTTPStatus.CREATED


@pytest.mark.parametrize(
    'custom_id', ['a' * 17, 'hello!', 'a/b', 'привет', 42]
)
def test_invalid_custom_id(client, custom_id):
    response = client.post(
        CREATE_URL, json={'url': LONG_URL, 'custom_id': custom_id}
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.get_json() == {'message': INVALID_SHORT}
    assert URLMap.query.count() == 0


@pytest.mark.parametrize('custom_id', ['docs', 'files'])
def test_taken_custom_id(client, url_map, custom_id):
    response = client.post(
        CREATE_URL, json={'url': LONG_URL, 'custom_id': custom_id}
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.get_json() == {'message': SHORT_EXISTS}


def test_get_original_url(client, url_map):
    response = client.get(f'/api/id/{url_map.short}/')

    assert response.status_code == HTTPStatus.OK
    assert response.get_json() == {'url': url_map.original}


def test_get_unknown_short_id(client):
    response = client.get('/api/id/unknown/')

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.get_json() == {'message': SHORT_NOT_FOUND}
