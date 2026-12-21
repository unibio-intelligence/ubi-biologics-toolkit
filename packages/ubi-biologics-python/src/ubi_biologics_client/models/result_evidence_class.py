from enum import StrEnum


class ResultEvidenceClass(StrEnum):
    COMPUTED_MEASUREMENT = "computed_measurement"
    EXPERIMENTAL = "experimental"
    HEURISTIC = "heuristic"
    PREDICTION = "prediction"

    def __str__(self) -> str:
        return str(self.value)
