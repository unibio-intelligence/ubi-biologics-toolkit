from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.api_envelope_dataset_query_response_links import (
        APIEnvelopeDatasetQueryResponseLinks,
    )
    from ..models.dataset_query_response import DatasetQueryResponse
    from ..models.response_meta import ResponseMeta


T = TypeVar("T", bound="APIEnvelopeDatasetQueryResponse")


@_attrs_define
class APIEnvelopeDatasetQueryResponse:
    """
    Attributes:
        data (DatasetQueryResponse):
        meta (ResponseMeta):
        links (APIEnvelopeDatasetQueryResponseLinks | Unset):
    """

    data: DatasetQueryResponse
    meta: ResponseMeta
    links: APIEnvelopeDatasetQueryResponseLinks | Unset = UNSET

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
        from ..models.api_envelope_dataset_query_response_links import (
            APIEnvelopeDatasetQueryResponseLinks,  # noqa: PLC0415
        )
        from ..models.dataset_query_response import (
            DatasetQueryResponse,  # noqa: PLC0415
        )
        from ..models.response_meta import ResponseMeta  # noqa: PLC0415

        d = dict(src_dict)
        data = DatasetQueryResponse.from_dict(d.pop("data"))

        meta = ResponseMeta.from_dict(d.pop("meta"))

        _links = d.pop("links", UNSET)
        links: APIEnvelopeDatasetQueryResponseLinks | Unset
        if isinstance(_links, Unset):
            links = UNSET
        else:
            links = APIEnvelopeDatasetQueryResponseLinks.from_dict(_links)

        api_envelope_dataset_query_response = cls(
            data=data,
            meta=meta,
            links=links,
        )

        return api_envelope_dataset_query_response
