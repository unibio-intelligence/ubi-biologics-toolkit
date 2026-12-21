from enum import StrEnum


class ProjectRole(StrEnum):
    EDITOR = "editor"
    MANAGER = "manager"
    VIEWER = "viewer"

    def __str__(self) -> str:
        return str(self.value)
