from enum import StrEnum


class WorkspaceContextResponseMode(StrEnum):
    ORGANIZATION = "organization"
    PERSONAL = "personal"

    def __str__(self) -> str:
        return str(self.value)
