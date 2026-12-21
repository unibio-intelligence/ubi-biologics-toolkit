from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.api_envelopelist_run_response_links import (
        APIEnvelopelistRunResponseLinks,
    )
    from ..models.response_meta import ResponseMeta
    from ..models.run_response import RunResponse


T = TypeVar("T", bound="APIEnvelopelistRunResponse")


@_attrs_define
class APIEnvelopelistRunResponse:
    """
    Attributes:
        data (list[RunResponse]):
        meta (ResponseMeta):
        links (APIEnvelopelistRunResponseLinks | Unset):
    """

    data: list[RunResponse]
    meta: ResponseMeta
    links: APIEnvelopelistRunResponseLinks | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        data = []
        for data_item_data in self.data:
            data_item = data_item_data.to_dict()
            data.append(data_item)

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
        from ..models.api_envelopelist_run_response_links import (
            APIEnvelopelistRunResponseLinks,  # noqa: PLC0415
        )
        from ..models.response_meta import ResponseMeta  # noqa: PLC0415
        from ..models.run_response import RunResponse  # noqa: PLC0415

        d = dict(src_dict)
        data = []
        _data = d.pop("data")
        for data_item_data in _data:
            data_item = RunResponse.from_dict(data_item_data)

            data.append(data_item)

        meta = ResponseMeta.from_dict(d.pop("meta"))

        _links = d.pop("links", UNSET)
        links: APIEnvelopelistRunResponseLinks | Unset
        if isinstance(_links, Unset):
            links = UNSET
        else:
            links = APIEnvelopelistRunResponseLinks.from_dict(_links)

        api_envelopelist_run_response = cls(
            data=data,
            meta=meta,
            links=links,
        )

        return api_envelopelist_run_response
