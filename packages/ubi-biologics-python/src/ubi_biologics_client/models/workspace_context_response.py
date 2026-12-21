from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.workspace_context_response_mode import WorkspaceContextResponseMode
from ..types import UNSET, Unset

T = TypeVar("T", bound="WorkspaceContextResponse")


@_attrs_define
class WorkspaceContextResponse:
    """
    Attributes:
        mode (WorkspaceContextResponseMode):
        organization_management_enabled (bool | Unset):  Default: False.
        personal_organization_id (None | str | Unset):
        personal_references_enabled (bool | Unset):  Default: False.
    """

    mode: WorkspaceContextResponseMode
    organization_management_enabled: bool | Unset = False
    personal_organization_id: None | str | Unset = UNSET
    personal_references_enabled: bool | Unset = False

    def to_dict(self) -> dict[str, Any]:
        mode = self.mode.value

        organization_management_enabled = self.organization_management_enabled

        personal_organization_id: None | str | Unset
        if isinstance(self.personal_organization_id, Unset):
            personal_organization_id = UNSET
        else:
            personal_organization_id = self.personal_organization_id

        personal_references_enabled = self.personal_references_enabled

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "mode": mode,
            }
        )
        if organization_management_enabled is not UNSET:
            field_dict["organization_management_enabled"] = (
                organization_management_enabled
            )
        if personal_organization_id is not UNSET:
            field_dict["personal_organization_id"] = personal_organization_id
        if personal_references_enabled is not UNSET:
            field_dict["personal_references_enabled"] = personal_references_enabled

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        mode = WorkspaceContextResponseMode(d.pop("mode"))

        organization_management_enabled = d.pop(
            "organization_management_enabled", UNSET
        )

        def _parse_personal_organization_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        personal_organization_id = _parse_personal_organization_id(
            d.pop("personal_organization_id", UNSET)
        )

        personal_references_enabled = d.pop("personal_references_enabled", UNSET)

        workspace_context_response = cls(
            mode=mode,
            organization_management_enabled=organization_management_enabled,
            personal_organization_id=personal_organization_id,
            personal_references_enabled=personal_references_enabled,
        )

        return workspace_context_response
