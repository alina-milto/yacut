"""Tests for uploading files to Yandex Disk.

A fake HTTP session replaces aiohttp, so no real requests are sent.
"""
import asyncio

import aiohttp
import pytest

from yacut import utils
from yacut.utils import (
    DOWNLOAD_LINK_URL, REQUEST_UPLOAD_URL, DiskUploadError,
    upload_files_to_disk
)

UPLOAD_HREF = 'https://uploader.example/upload'


class FakeResponse:
    def __init__(self, payload=None, error=False):
        self.payload = payload
        self.error = error

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    def raise_for_status(self):
        if self.error:
            raise aiohttp.ClientError('Server error')

    async def json(self):
        return self.payload


class FakeSession:
    """Remembers requests and answers like the Yandex Disk API."""

    fail = False
    requests = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    def get(self, url, headers=None, params=None):
        FakeSession.requests.append(('GET', url, params))
        if url == REQUEST_UPLOAD_URL:
            return FakeResponse({'href': UPLOAD_HREF}, error=self.fail)
        if url == DOWNLOAD_LINK_URL:
            return FakeResponse({'href': f'https://disk/{params["path"]}'})
        raise AssertionError(f'Unexpected URL: {url}')

    def put(self, url, data=None):
        FakeSession.requests.append(('PUT', url, None))
        return FakeResponse()


@pytest.fixture
def fake_session(monkeypatch):
    FakeSession.fail = False
    FakeSession.requests = []
    monkeypatch.setattr(utils.aiohttp, 'ClientSession', FakeSession)
    return FakeSession


def upload(files_data, token='token'):
    return asyncio.run(upload_files_to_disk(files_data, token))


def test_upload_returns_download_links(fake_session):
    links = upload([('cat.png', b'data')])

    assert len(links) == 1
    assert links[0].endswith('_cat.png')
    assert ('PUT', UPLOAD_HREF, None) in fake_session.requests


def test_files_with_same_name_get_different_paths(fake_session):
    upload([('cat.png', b'1'), ('cat.png', b'2')])

    paths = [
        params['path'] for method, url, params in fake_session.requests
        if url == REQUEST_UPLOAD_URL
    ]
    assert len(paths) == 2
    assert len(set(paths)) == 2


def test_disk_error_raises_disk_upload_error(fake_session):
    fake_session.fail = True

    with pytest.raises(DiskUploadError):
        upload([('cat.png', b'data')])


def test_missing_token_raises_disk_upload_error(fake_session):
    with pytest.raises(DiskUploadError):
        upload([('cat.png', b'data')], token='')
    assert fake_session.requests == []
