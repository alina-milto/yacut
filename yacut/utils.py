"""Asynchronous file uploads to Yandex Disk."""
import asyncio
import uuid

import aiohttp

API_HOST = 'https://cloud-api.yandex.net'
API_VERSION = 'v1'
REQUEST_UPLOAD_URL = f'{API_HOST}/{API_VERSION}/disk/resources/upload'
DOWNLOAD_LINK_URL = f'{API_HOST}/{API_VERSION}/disk/resources/download'
APP_FOLDER = 'app:/'


class DiskUploadError(Exception):
    """Raised when files cannot be uploaded to Yandex Disk."""


async def upload_file(session, file_name, file_data, headers):
    """Upload one file and return its download link.

    A random prefix keeps files with the same name from overwriting
    each other.
    """
    path = f'{APP_FOLDER}{uuid.uuid4().hex}_{file_name}'
    async with session.get(
        REQUEST_UPLOAD_URL, headers=headers, params={'path': path}
    ) as response:
        response.raise_for_status()
        upload_url = (await response.json())['href']
    async with session.put(upload_url, data=file_data) as response:
        response.raise_for_status()
    async with session.get(
        DOWNLOAD_LINK_URL, headers=headers, params={'path': path}
    ) as response:
        response.raise_for_status()
        return (await response.json())['href']


async def upload_files_to_disk(files_data, disk_token):
    """Upload all files at the same time and return their links."""
    if not disk_token:
        raise DiskUploadError('DISK_TOKEN is not set.')
    headers = {'Authorization': f'OAuth {disk_token}'}
    try:
        async with aiohttp.ClientSession() as session:
            return await asyncio.gather(*[
                upload_file(session, name, data, headers)
                for name, data in files_data
            ])
    except (aiohttp.ClientError, KeyError) as error:
        raise DiskUploadError(str(error)) from error
