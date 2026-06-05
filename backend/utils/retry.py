"""
Retry helper for Gemini API calls.
Handles 429 RESOURCE_EXHAUSTED by waiting and retrying with exponential backoff.
"""
import time
import logging

logger = logging.getLogger(__name__)


def call_with_retry(fn, max_retries: int = 5, base_wait: float = 20.0):
    """
    Call fn() and retry on 429 / RESOURCE_EXHAUSTED errors.

    Args:
        fn: Zero-argument callable that makes a Gemini API call.
        max_retries: Maximum number of retry attempts.
        base_wait: Seconds to wait before the first retry. Doubles each attempt.

    Returns:
        The return value of fn() on success.

    Raises:
        The last exception if all retries are exhausted.
    """
    last_exc = None
    wait = base_wait

    for attempt in range(max_retries + 1):
        try:
            return fn()
        except Exception as e:
            err_str = str(e)
            is_rate_limit = (
                "429" in err_str
                or "RESOURCE_EXHAUSTED" in err_str
                or "quota" in err_str.lower()
            )
            if is_rate_limit and attempt < max_retries:
                # Try to honour the retryDelay from the error message
                retry_delay = _parse_retry_delay(err_str)
                actual_wait = max(retry_delay, wait)
                logger.warning(
                    f"Rate limit hit (attempt {attempt + 1}/{max_retries}). "
                    f"Waiting {actual_wait:.0f}s before retry..."
                )
                time.sleep(actual_wait)
                wait *= 2  # exponential backoff
                last_exc = e
            else:
                raise

    raise last_exc


def _parse_retry_delay(err_str: str) -> float:
    """Extract retryDelay seconds from the Gemini error message if present."""
    import re
    # Matches patterns like "'retryDelay': '17.734809915s'"
    match = re.search(r"retryDelay['\"]?\s*:\s*['\"]?([\d.]+)s", err_str)
    if match:
        return float(match.group(1)) + 2  # add a small buffer
    return 0.0
