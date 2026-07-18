import os

# UI
UI_BASE_URL = os.environ.get("UI_BASE_URL", "https://www.chitai-gorod.ru")
BROWSER = os.environ.get("BROWSER", "chrome")
HEADLESS = os.environ.get("HEADLESS", "true").lower() == "true"

# API
API_BASE_URL = os.environ.get("API_BASE_URL", "https://api.example.com")
API_VERSION = os.environ.get("API_VERSION", "v1")

FULL_API_URL = f"{API_BASE_URL}/{API_VERSION}"
