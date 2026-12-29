"""Environment configuration for the framework.

The base URL comes from the API_BASE_URL environment variable so the same
suite can be pointed at the local stub (default), a staging environment,
or CI, without code changes.
"""
import os

BASE_URL = os.environ.get("API_BASE_URL", "http://127.0.0.1:8765")
REQUEST_TIMEOUT = float(os.environ.get("API_TIMEOUT", "10"))
