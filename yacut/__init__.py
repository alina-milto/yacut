"""YaCut application: Flask app, database and migrations."""
from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

from settings import config

app = Flask(__name__)
app.config.from_object(config)
if not app.config['SECRET_KEY']:
    raise RuntimeError('The SECRET_KEY environment variable is not set.')
db = SQLAlchemy(app)
migrate = Migrate(app, db)

from yacut import models, views, api_views, error_handlers
