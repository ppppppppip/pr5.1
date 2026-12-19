from dataclasses import dataclass

@dataclass(frozen=True)
class Reading:
    source: str
    external_id: str
    value: int

class ReadingStore:
    def __init__(self):
        self._rows = []

    def save(self, reading):
        self._rows.append(reading)

    def all(self):
        return list(self._rows)
