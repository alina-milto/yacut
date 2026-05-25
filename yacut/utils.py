import asyncio
import random
import string

import aiohttp

API_HOST = 'https://cloud-api.yandex.net'
API_VERSION = 'v1'
REQUEST_UPLOAD_URL = f'{API_HOST}/{API_VERSION}/disk/resources/upload'
DOWNLOAD_LINK_URL = f'{API_HOST}/{API_VERSION}/disk/resources/download'

MAX_ATTEMPTS = 10
SYMBOLS = string.ascii_letters + string.digits
SHORT_LINK_LENGTH = 6


def get_unique_short_id():
    from yacut.models import URLMap
    for _ in range(MAX_ATTEMPTS):
        short_id = ''.join(
            random.choice(SYMBOLS) for _ in range(SHORT_LINK_LENGTH)
        )
        if not URLMap.query.filter_by(short=short_id).first():
            return short_id
    raise RuntimeError(
        'Не удалось сгенерировать уникальный идентификатор.'
    )


async def upload_file(session, file_name, file_data, disk_token):
    headers = {'Authorization': f'OAuth {disk_token}'}
    async with session.get(
        REQUEST_UPLOAD_URL,
        headers=headers,
        params={'path': f'app:/{file_name}', 'overwrite': 'true'}
    ) as response:
        data = await response.json()
        upload_url = data['href']
    async with session.put(upload_url, data=file_data) as response:
        pass
    async with session.get(
        DOWNLOAD_LINK_URL,
        headers=headers,
        params={'path': f'app:/{file_name}'}
    ) as response:
        data = await response.json()
        download_link = data['href']
    return file_name, download_link


async def upload_files_to_disk(files_data, disk_token):
    async with aiohttp.ClientSession() as session:
        tasks = [
            upload_file(session, name, data, disk_token)
            for name, data in files_data
        ]
        return await asyncio.gather(*tasks)
