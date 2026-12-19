"""Small, bounded retry policy; non-idempotent operations are never blindly retried."""
from dataclasses import dataclass

@dataclass(frozen=True)
class RetryDecision:
    allowed: bool
    attempts: int
    reason: str

def decide_retry(*, transient: bool, idempotent: bool, attempt: int, max_attempts: int = 2) -> RetryDecision:
    if max_attempts < 0 or max_attempts > 3 or attempt < 0:
        raise ValueError("Invalid retry bounds")
    if not transient:
        return RetryDecision(False, attempt, "Failure is not transient.")
    if not idempotent:
        return RetryDecision(False, attempt, "Operation is not known to be idempotent.")
    if attempt >= max_attempts:
        return RetryDecision(False, attempt, "Retry budget exhausted.")
    return RetryDecision(True, attempt + 1, "Transient idempotent operation may be retried.")
