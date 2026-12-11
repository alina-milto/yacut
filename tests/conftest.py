"""Shared fixtures: a test app with an in-memory database."""
import pytest

from yacut import app as flask_app
from yacut import db
from yacut.models import URLMap


@pytest.fixture
def app():
    flask_app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    with flask_app.app_context():
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def url_map(app):
    return URLMap.create('https://www.python.org/doc/', 'docs')
