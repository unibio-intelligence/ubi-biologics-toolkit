from enum import StrEnum


class RunMode(StrEnum):
    EXECUTE = "execute"
    PREVIEW = "preview"

    def __str__(self) -> str:
        return str(self.value)
