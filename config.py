"""Test settings. Every value can be overridden with an environment variable."""

import os

UI_BASE_URL = os.getenv("UI_BASE_URL", "https://www.saucedemo.com")
API_BASE_URL = os.getenv("API_BASE_URL", "https://dummyjson.com")

# Public demo accounts published by saucedemo.com and dummyjson.com
UI_PASSWORD = os.getenv("UI_PASSWORD", "secret_sauce")
API_USERNAME = os.getenv("API_USERNAME", "emilys")
API_PASSWORD = os.getenv("API_PASSWORD", "emilyspass")

API_TIMEOUT = float(os.getenv("API_TIMEOUT", "15"))
