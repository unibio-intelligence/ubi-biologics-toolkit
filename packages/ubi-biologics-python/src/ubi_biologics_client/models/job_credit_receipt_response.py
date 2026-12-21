from __future__ import annotations

from collections.abc import Mapping
from typing import (
    Any,
    Literal,
    TypeVar,
    cast,
)

from attrs import define as _attrs_define

from ..models.credit_charge_state import CreditChargeState
from ..models.job_credit_receipt_response_unavailable_figures_item import (
    JobCreditReceiptResponseUnavailableFiguresItem,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="JobCreditReceiptResponse")


@_attrs_define
class JobCreditReceiptResponse:
    """Explicit credit figures for one Job; null means the figure is unavailable.

    Attributes:
        accepted_credits (int): Fixed price snapshotted on the Job when it was accepted.
        charge_state (CreditChargeState): Where a Job's fixed credit price stands in the charge lifecycle.
        estimated_credits (int): Fixed price shown before submission.
        released_credits (int): Reservation released because the Job never started.
        statement (str):
        billing_unit (Literal['credits'] | Unset):  Default: 'credits'.
        charged_credits (int | None | Unset): Credits charged; null when unavailable.
        refunded_credits (int | None | Unset): Credits refunded; null when unavailable.
        unavailable_figures (list[JobCreditReceiptResponseUnavailableFiguresItem] | Unset):
    """

    accepted_credits: int
    charge_state: CreditChargeState
    estimated_credits: int
    released_credits: int
    statement: str
    billing_unit: Literal["credits"] | Unset = "credits"
    charged_credits: int | None | Unset = UNSET
    refunded_credits: int | None | Unset = UNSET
    unavailable_figures: (
        list[JobCreditReceiptResponseUnavailableFiguresItem] | Unset
    ) = UNSET

    def to_dict(self) -> dict[str, Any]:
        accepted_credits = self.accepted_credits

        charge_state = self.charge_state.value

        estimated_credits = self.estimated_credits

        released_credits = self.released_credits

        statement = self.statement

        billing_unit = self.billing_unit

        charged_credits: int | None | Unset
        if isinstance(self.charged_credits, Unset):
            charged_credits = UNSET
        else:
            charged_credits = self.charged_credits

        refunded_credits: int | None | Unset
        if isinstance(self.refunded_credits, Unset):
            refunded_credits = UNSET
        else:
            refunded_credits = self.refunded_credits

        unavailable_figures: list[str] | Unset = UNSET
        if not isinstance(self.unavailable_figures, Unset):
            unavailable_figures = []
            for unavailable_figures_item_data in self.unavailable_figures:
                unavailable_figures_item = unavailable_figures_item_data.value
                unavailable_figures.append(unavailable_figures_item)

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "accepted_credits": accepted_credits,
                "charge_state": charge_state,
                "estimated_credits": estimated_credits,
                "released_credits": released_credits,
                "statement": statement,
            }
        )
        if billing_unit is not UNSET:
            field_dict["billing_unit"] = billing_unit
        if charged_credits is not UNSET:
            field_dict["charged_credits"] = charged_credits
        if refunded_credits is not UNSET:
            field_dict["refunded_credits"] = refunded_credits
        if unavailable_figures is not UNSET:
            field_dict["unavailable_figures"] = unavailable_figures

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        accepted_credits = d.pop("accepted_credits")

        charge_state = CreditChargeState(d.pop("charge_state"))

        estimated_credits = d.pop("estimated_credits")

        released_credits = d.pop("released_credits")

        statement = d.pop("statement")

        billing_unit = cast(Literal["credits"] | Unset, d.pop("billing_unit", UNSET))
        if billing_unit != "credits" and not isinstance(billing_unit, Unset):
            raise ValueError(
                f"billing_unit must match const 'credits', got '{billing_unit}'"
            )

        def _parse_charged_credits(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        charged_credits = _parse_charged_credits(d.pop("charged_credits", UNSET))

        def _parse_refunded_credits(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        refunded_credits = _parse_refunded_credits(d.pop("refunded_credits", UNSET))

        _unavailable_figures = d.pop("unavailable_figures", UNSET)
        unavailable_figures: (
            list[JobCreditReceiptResponseUnavailableFiguresItem] | Unset
        ) = UNSET
        if _unavailable_figures is not UNSET:
            unavailable_figures = []
            for unavailable_figures_item_data in _unavailable_figures:
                unavailable_figures_item = (
                    JobCreditReceiptResponseUnavailableFiguresItem(
                        unavailable_figures_item_data
                    )
                )

                unavailable_figures.append(unavailable_figures_item)

        job_credit_receipt_response = cls(
            accepted_credits=accepted_credits,
            charge_state=charge_state,
            estimated_credits=estimated_credits,
            released_credits=released_credits,
            statement=statement,
            billing_unit=billing_unit,
            charged_credits=charged_credits,
            refunded_credits=refunded_credits,
            unavailable_figures=unavailable_figures,
        )

        return job_credit_receipt_response
