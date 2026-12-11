"""REST API: create a short link and get the original link."""
from http import HTTPStatus
from urllib.parse import urlparse

from flask import jsonify, request

from yacut import app
from yacut.constants import (
    INVALID_SHORT, INVALID_URL, NO_REQUEST_BODY, SHORT_NOT_FOUND, URL_REQUIRED
)
from yacut.error_handlers import InvalidAPIUsage
from yacut.models import ShortLinkError, URLMap


def is_valid_url(url):
    """Check that the value is an http(s) URL with a domain."""
    if not isinstance(url, str):
        return False
    parsed = urlparse(url)
    return parsed.scheme in ('http', 'https') and bool(parsed.netloc)


@app.route('/api/id/', methods=['POST'])
def create_id():
    """Create a short link from JSON ``{"url": ..., "custom_id": ...}``."""
    data = request.get_json(force=True, silent=True)
    if not data or not isinstance(data, dict):
        raise InvalidAPIUsage(NO_REQUEST_BODY)
    if 'url' not in data:
        raise InvalidAPIUsage(URL_REQUIRED)
    if not is_valid_url(data['url']):
        raise InvalidAPIUsage(INVALID_URL)
    custom_id = data.get('custom_id')
    if custom_id is not None and not isinstance(custom_id, str):
        raise InvalidAPIUsage(INVALID_SHORT)
    try:
        url_map = URLMap.create(data['url'], custom_id)
    except ShortLinkError as error:
        raise InvalidAPIUsage(str(error))
    return jsonify({
        'url': url_map.original,
        'short_link': url_map.get_short_link(),
    }), HTTPStatus.CREATED


@app.route('/api/id/<string:short_id>/', methods=['GET'])
def get_url(short_id):
    """Return the original link for a short name."""
    url_map = URLMap.get(short_id)
    if not url_map:
        raise InvalidAPIUsage(SHORT_NOT_FOUND, HTTPStatus.NOT_FOUND)
    return jsonify({'url': url_map.original}), HTTPStatus.OK
