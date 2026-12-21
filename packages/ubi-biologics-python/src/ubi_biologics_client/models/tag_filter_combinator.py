from enum import StrEnum


class TagFilterCombinator(StrEnum):
    ALL = "all"
    ANY = "any"

    def __str__(self) -> str:
        return str(self.value)
