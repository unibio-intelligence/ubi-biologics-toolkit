from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.api_envelope_capability_response_links import (
        APIEnvelopeCapabilityResponseLinks,
    )
    from ..models.capability_response import CapabilityResponse
    from ..models.response_meta import ResponseMeta


T = TypeVar("T", bound="APIEnvelopeCapabilityResponse")


@_attrs_define
class APIEnvelopeCapabilityResponse:
    """
    Attributes:
        data (CapabilityResponse):
        meta (ResponseMeta):
        links (APIEnvelopeCapabilityResponseLinks | Unset):
    """

    data: CapabilityResponse
    meta: ResponseMeta
    links: APIEnvelopeCapabilityResponseLinks | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        data = self.data.to_dict()

        meta = self.meta.to_dict()

        links: dict[str, Any] | Unset = UNSET
        if not isinstance(self.links, Unset):
            links = self.links.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "data": data,
                "meta": meta,
            }
        )
        if links is not UNSET:
            field_dict["links"] = links

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.api_envelope_capability_response_links import (
            APIEnvelopeCapabilityResponseLinks,  # noqa: PLC0415
        )
        from ..models.capability_response import CapabilityResponse  # noqa: PLC0415
        from ..models.response_meta import ResponseMeta  # noqa: PLC0415

        d = dict(src_dict)
        data = CapabilityResponse.from_dict(d.pop("data"))

        meta = ResponseMeta.from_dict(d.pop("meta"))

        _links = d.pop("links", UNSET)
        links: APIEnvelopeCapabilityResponseLinks | Unset
        if isinstance(_links, Unset):
            links = UNSET
        else:
            links = APIEnvelopeCapabilityResponseLinks.from_dict(_links)

        api_envelope_capability_response = cls(
            data=data,
            meta=meta,
            links=links,
        )

        return api_envelope_capability_response
