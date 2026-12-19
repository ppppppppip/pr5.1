from .importer import ImportResult

class JobRegistry:
    def __init__(self):
        self._jobs = set()

    def register(self, job_id):
        if job_id in self._jobs:
            return False
        self._jobs.add(job_id)
        return True

class JobRunner:
    def __init__(self, registry, importer):
        self.registry = registry
        self.importer = importer

    def run(self, job_id, source, lines):
        if not self.registry.register(job_id):
            return ImportResult("SKIPPED", 0)
        return self.importer.load(source, lines)
