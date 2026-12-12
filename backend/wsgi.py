"""Gunicorn entry point; all hosted secrets come from environment settings."""
import os
from backend.hosted import from_environment

application = from_environment(os.environ)
