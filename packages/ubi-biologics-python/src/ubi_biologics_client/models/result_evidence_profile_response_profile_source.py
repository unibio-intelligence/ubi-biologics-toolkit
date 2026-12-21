from enum import StrEnum


class ResultEvidenceProfileResponseProfileSource(StrEnum):
    CAPABILITY = "capability"
    TOOL = "tool"

    def __str__(self) -> str:
        return str(self.value)
