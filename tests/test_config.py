"""Tests for application settings."""
import os
import subprocess
import sys


def test_app_does_not_start_without_secret_key():
    env = {key: value for key, value in os.environ.items()
           if key != 'SECRET_KEY'}
    result = subprocess.run(
        [sys.executable, '-c', 'import yacut'],
        env=env, capture_output=True, text=True,
    )

    assert result.returncode != 0
    assert 'SECRET_KEY' in result.stderr
