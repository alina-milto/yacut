"""Tests for the URLMap model."""
import pytest

from yacut.constants import (
    GENERATED_SHORT_LENGTH, SHORT_ALLOWED_SYMBOLS, SHORT_GENERATION_FAILED
)
from yacut.models import ShortLinkError, URLMap


def test_generated_short_uses_allowed_symbols(app):
    short = URLMap.get_unique_short()

    assert len(short) == GENERATED_SHORT_LENGTH
    assert set(short) <= set(SHORT_ALLOWED_SYMBOLS)


def test_generation_gives_up_when_all_shorts_are_taken(app, monkeypatch):
    URLMap.create('https://example.com', 'taken')
    monkeypatch.setattr('random.choices', lambda *args, **kwargs: 'taken')

    with pytest.raises(ShortLinkError, match=SHORT_GENERATION_FAILED):
        URLMap.get_unique_short()


def test_get_short_link(app, url_map):
    with app.test_request_context():
        assert url_map.get_short_link() == 'http://localhost/docs'
