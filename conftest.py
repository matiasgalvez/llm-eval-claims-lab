import time
import pytest

# Gemini free tier allows 15 requests/minute; each test makes several judge calls.
# Pause between tests so a full run stays under the limit.
@pytest.fixture(autouse=True)
def respect_free_tier_rate_limit():
    yield
    time.sleep(25)
