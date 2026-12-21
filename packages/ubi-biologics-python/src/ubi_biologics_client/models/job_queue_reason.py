from enum import StrEnum


class JobQueueReason(StrEnum):
    CANCELLATION_PENDING = "cancellation_pending"
    RETRY_BACKOFF = "retry_backoff"
    STARTING_COMPUTE = "starting_compute"
    START_DEADLINE_PASSED = "start_deadline_passed"
    WAITING_FOR_WORKER = "waiting_for_worker"

    def __str__(self) -> str:
        return str(self.value)
