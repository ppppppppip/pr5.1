from dataclasses import dataclass


@dataclass(frozen=True)
class Reading:
    source: str
    external_id: str
    value: int


class ConflictError(ValueError):
    """Запись с таким ключом уже есть, но с другим значением."""


class ReadingStore:
    def __init__(self):
        self._rows = {}

    def save(self, reading):
        """True — запись добавлена, False — точный повтор, иначе ConflictError."""
        key = (reading.source, reading.external_id)
        existing = self._rows.get(key)
        if existing is None:
            self._rows[key] = reading
            return True
        if existing.value == reading.value:
            return False
        raise ConflictError(
            f"конфликт: {reading.external_id} уже имеет значение "
            f"{existing.value}, получено {reading.value}")

    def all(self):
        return list(self._rows.values())