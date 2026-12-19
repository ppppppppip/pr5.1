from dataclasses import dataclass

@dataclass(frozen=True)
class ImportResult:
    status: str
    imported: int

class ImportService:
    def __init__(self, decoder, store):
        self.decoder = decoder
        self.store = store

    def load(self, source, lines):
        count = 0
        for line in lines:
            reading = self.decoder.decode(source, line)
            if reading is not None:
                self.store.save(reading)
                count += 1
        return ImportResult("SUCCESS", count)
