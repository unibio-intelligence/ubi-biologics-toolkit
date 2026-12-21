from enum import StrEnum


class CapabilityResponseApprovalPolicy(StrEnum):
    ALWAYS = "always"
    NONE = "none"
    ORGANIZATION_POLICY = "organization_policy"

    def __str__(self) -> str:
        return str(self.value)
