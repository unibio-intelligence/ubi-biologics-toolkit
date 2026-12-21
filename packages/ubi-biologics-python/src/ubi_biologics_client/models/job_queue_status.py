from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.job_queue_reason import JobQueueReason
from ..types import UNSET, Unset

T = TypeVar("T", bound="JobQueueStatus")


@_attrs_define
class JobQueueStatus:
    """Actionable waiting state for a Job that no worker has started yet.

    Attributes:
        message (str):
        poll_after_seconds (int):
        queued_seconds (float):
        reason (JobQueueReason): Why a Job that has not started is still waiting.
        deadline_action (None | str | Unset):
        start_deadline (None | str | Unset):
    """

    message: str
    poll_after_seconds: int
    queued_seconds: float
    reason: JobQueueReason
    deadline_action: None | str | Unset = UNSET
    start_deadline: None | str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        message = self.message

        poll_after_seconds = self.poll_after_seconds

        queued_seconds = self.queued_seconds

        reason = self.reason.value

        deadline_action: None | str | Unset
        if isinstance(self.deadline_action, Unset):
            deadline_action = UNSET
        else:
            deadline_action = self.deadline_action

        start_deadline: None | str | Unset
        if isinstance(self.start_deadline, Unset):
            start_deadline = UNSET
        else:
            start_deadline = self.start_deadline

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "message": message,
                "poll_after_seconds": poll_after_seconds,
                "queued_seconds": queued_seconds,
                "reason": reason,
            }
        )
        if deadline_action is not UNSET:
            field_dict["deadline_action"] = deadline_action
        if start_deadline is not UNSET:
            field_dict["start_deadline"] = start_deadline

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        message = d.pop("message")

        poll_after_seconds = d.pop("poll_after_seconds")

        queued_seconds = d.pop("queued_seconds")

        reason = JobQueueReason(d.pop("reason"))

        def _parse_deadline_action(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        deadline_action = _parse_deadline_action(d.pop("deadline_action", UNSET))

        def _parse_start_deadline(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        start_deadline = _parse_start_deadline(d.pop("start_deadline", UNSET))

        job_queue_status = cls(
            message=message,
            poll_after_seconds=poll_after_seconds,
            queued_seconds=queued_seconds,
            reason=reason,
            deadline_action=deadline_action,
            start_deadline=start_deadline,
        )

        return job_queue_status
