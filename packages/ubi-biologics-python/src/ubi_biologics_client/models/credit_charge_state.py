from enum import StrEnum


class CreditChargeState(StrEnum):
    CHARGED = "charged"
    RELEASED = "released"
    RESERVED = "reserved"
    UNAVAILABLE = "unavailable"

    def __str__(self) -> str:
        return str(self.value)
