from .importer import ImportResult


class JobRegistry:
    """Хранит только успешно завершённые задания."""

    def __init__(self):
        self._done = set()

    def is_done(self, job_id):
        return job_id in self._done

    def mark_done(self, job_id):
        self._done.add(job_id)


class JobRunner:
    def __init__(self, registry, importer):
        self.registry = registry
        self.importer = importer

    def run(self, job_id, source, lines):
        if self.registry.is_done(job_id):
            return ImportResult("SKIPPED", 0)
        result = self.importer.load(source, lines)
        if result.status == "SUCCESS":
            self.registry.mark_done(job_id)
        return result