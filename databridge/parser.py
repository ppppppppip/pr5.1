from .records import Reading


class ParseError(ValueError):
    """Строка не соответствует формату: внешний идентификатор, значение."""


class CsvDecoder:
    def decode(self, source, line):
        parts = line.split(",")
        if len(parts) != 2:
            raise ParseError(f"ожидается 2 поля, получено {len(parts)}")
        external_id, raw_value = parts[0].strip(), parts[1].strip()
        if not external_id:
            raise ParseError("пустой внешний идентификатор")
        try:
            value = int(raw_value)
        except ValueError:
            raise ParseError(f"значение не целое число: {raw_value!r}") from None
        if value < 0:
            raise ParseError(f"значение отрицательное: {value}")
        return Reading(source, external_id, value)