from .records import Reading

class CsvDecoder:
    def decode(self, source, line):
        try:
            external_id, raw_value = line.split(",")
            if not external_id.strip():
                return None
            value = int(raw_value)
            if value < 0:
                return None
            return Reading(source, external_id.strip(), value)
        except ValueError:
            return None
