from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="UsagePlanLimitsResponse")


@_attrs_define
class UsagePlanLimitsResponse:
    """
    Attributes:
        active_gpu_jobs (int):
        active_jobs (int):
        chat_responses (int):
        cpu_scientific_jobs (int):
        gpu_scientific_jobs (int):
        monthly_scientific_credits (int):
        scientific_credits (int):
        window_seconds (int):
        monthly_gpu_scientific_jobs (int | None | Unset):
    """

    active_gpu_jobs: int
    active_jobs: int
    chat_responses: int
    cpu_scientific_jobs: int
    gpu_scientific_jobs: int
    monthly_scientific_credits: int
    scientific_credits: int
    window_seconds: int
    monthly_gpu_scientific_jobs: int | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        active_gpu_jobs = self.active_gpu_jobs

        active_jobs = self.active_jobs

        chat_responses = self.chat_responses

        cpu_scientific_jobs = self.cpu_scientific_jobs

        gpu_scientific_jobs = self.gpu_scientific_jobs

        monthly_scientific_credits = self.monthly_scientific_credits

        scientific_credits = self.scientific_credits

        window_seconds = self.window_seconds

        monthly_gpu_scientific_jobs: int | None | Unset
        if isinstance(self.monthly_gpu_scientific_jobs, Unset):
            monthly_gpu_scientific_jobs = UNSET
        else:
            monthly_gpu_scientific_jobs = self.monthly_gpu_scientific_jobs

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "active_gpu_jobs": active_gpu_jobs,
                "active_jobs": active_jobs,
                "chat_responses": chat_responses,
                "cpu_scientific_jobs": cpu_scientific_jobs,
                "gpu_scientific_jobs": gpu_scientific_jobs,
                "monthly_scientific_credits": monthly_scientific_credits,
                "scientific_credits": scientific_credits,
                "window_seconds": window_seconds,
            }
        )
        if monthly_gpu_scientific_jobs is not UNSET:
            field_dict["monthly_gpu_scientific_jobs"] = monthly_gpu_scientific_jobs

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        active_gpu_jobs = d.pop("active_gpu_jobs")

        active_jobs = d.pop("active_jobs")

        chat_responses = d.pop("chat_responses")

        cpu_scientific_jobs = d.pop("cpu_scientific_jobs")

        gpu_scientific_jobs = d.pop("gpu_scientific_jobs")

        monthly_scientific_credits = d.pop("monthly_scientific_credits")

        scientific_credits = d.pop("scientific_credits")

        window_seconds = d.pop("window_seconds")

        def _parse_monthly_gpu_scientific_jobs(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        monthly_gpu_scientific_jobs = _parse_monthly_gpu_scientific_jobs(
            d.pop("monthly_gpu_scientific_jobs", UNSET)
        )

        usage_plan_limits_response = cls(
            active_gpu_jobs=active_gpu_jobs,
            active_jobs=active_jobs,
            chat_responses=chat_responses,
            cpu_scientific_jobs=cpu_scientific_jobs,
            gpu_scientific_jobs=gpu_scientific_jobs,
            monthly_scientific_credits=monthly_scientific_credits,
            scientific_credits=scientific_credits,
            window_seconds=window_seconds,
            monthly_gpu_scientific_jobs=monthly_gpu_scientific_jobs,
        )

        return usage_plan_limits_response
