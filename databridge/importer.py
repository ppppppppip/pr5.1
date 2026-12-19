from dataclasses import dataclass
from .parser import ParseError
from .records import ConflictError

@dataclass(frozen=True)
class RowError:
    line: int
    reason: str


@dataclass(frozen=True)
class ImportResult:
    status: str
    imported: int
    errors: tuple = ()


class ImportService:
    def __init__(self, decoder, store):
        self.decoder = decoder
        self.store = store

    def load(self, source, lines):
        imported = 0
        accepted = 0
        errors = []
        for number, line in enumerate(lines, start=1):
            try:
                reading = self.decoder.decode(source, line)
                if self.store.save(reading):
                    imported += 1
                accepted += 1
            except (ParseError, ConflictError) as exc:
                errors.append(RowError(number, str(exc)))
        if not errors:
            status = "SUCCESS"
        elif accepted:
            status = "PARTIAL"
        else:
            status = "FAILED"
        return ImportResult(status, imported, tuple(errors))