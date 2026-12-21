from enum import StrEnum


class RunCreditReceiptResponseUnavailableFiguresItem(StrEnum):
    CHARGED_CREDITS = "charged_credits"
    REFUNDED_CREDITS = "refunded_credits"

    def __str__(self) -> str:
        return str(self.value)
