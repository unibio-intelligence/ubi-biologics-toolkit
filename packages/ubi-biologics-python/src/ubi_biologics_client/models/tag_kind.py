from enum import StrEnum


class TagKind(StrEnum):
    MANUAL = "manual"
    SMART = "smart"

    def __str__(self) -> str:
        return str(self.value)
