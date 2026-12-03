"""Fail-closed retry policy: never retry authoring/canon failures as media faults."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib, re
NON_RETRYABLE = {
    "DIALOGUE_WORD_COUNT_OUT_OF_RANGE", "MASTER_REGISTER_MISSING",
    "EPISODE_MANIFEST_MISSING", "UNAPPROVED_CHARACTER", "CANON_LOCK_MISMATCH",
    "EPISODE_NOT_FOUND", "EPISODE_STATUS_MISSING",
}
@dataclass(frozen=True)
class RetryDecision:
    retry: bool
    code: str
    reason: str
def input_sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
def error_signature(error: str) -> str:
    normalized = re.sub(r"\b\d+(?:\.\d+)?\b", "<N>", str(error).upper())
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()
def should_retry(*, input_text: str, initial_input_sha: str, initial_signature: str,
                 new_input_text: str, new_signature: str, attempt: int,
                 max_retries: int = 3, error_code: str = "") -> RetryDecision:
    current_sha = input_sha(input_text)
    new_sha = input_sha(new_input_text)
    if error_code in NON_RETRYABLE:
        return RetryDecision(False, error_code, "AUTHORING_HOLD_NO_MEDIA_RETRY")
    if current_sha != initial_input_sha or new_sha != initial_input_sha:
        return RetryDecision(False, "INPUT_CHANGED_DURING_RETRY", "STOP_AND_REQUIRE_REVIEW")
    if initial_signature == new_signature:
        return RetryDecision(False, "SAME_INPUT_SHA_AND_SAME_ERROR_EARLY_STOP",
                             "SAME_INPUT_SHA_AND_SAME_ERROR_EARLY_STOP")
    if attempt >= max_retries:
        return RetryDecision(False, "RETRY_LIMIT_REACHED", "MAX_RECOVERABLE_RETRIES_EXHAUSTED")
    return RetryDecision(True, "RECOVERABLE_ERROR_CHANGED", "RETRY_ONCE_WITH_SAME_AUTHORED_INPUT")
