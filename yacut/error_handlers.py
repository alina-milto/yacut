"""Error handlers for the API and the website."""
from http import HTTPStatus

from flask import jsonify, render_template

from yacut import app


class InvalidAPIUsage(Exception):
    """API error that is returned to the client as JSON."""

    status_code = HTTPStatus.BAD_REQUEST

    def __init__(self, message, status_code=None):
        super().__init__()
        self.message = message
        if status_code is not None:
            self.status_code = status_code

    def to_dict(self):
        return {'message': self.message}


@app.errorhandler(InvalidAPIUsage)
def invalid_api_usage(error):
    """Return an API error as ``{"message": ...}``."""
    return jsonify(error.to_dict()), error.status_code


@app.errorhandler(HTTPStatus.NOT_FOUND)
def page_not_found(error):
    """Show the 404 page."""
    return render_template('404.html'), HTTPStatus.NOT_FOUND
