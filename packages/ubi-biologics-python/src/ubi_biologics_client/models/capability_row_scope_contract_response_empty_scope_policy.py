from enum import StrEnum


class CapabilityRowScopeContractResponseEmptyScopePolicy(StrEnum):
    NOT_APPLICABLE = "not_applicable"
    REJECT = "reject"

    def __str__(self) -> str:
        return str(self.value)
