from enum import StrEnum


class ProjectListView(StrEnum):
    ALL = "all"
    FAVORITES = "favorites"
    RECENT = "recent"
    TRASH = "trash"

    def __str__(self) -> str:
        return str(self.value)
