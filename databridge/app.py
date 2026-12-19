from .records import ReadingStore
from .parser import CsvDecoder
from .importer import ImportService
from .jobs import JobRegistry, JobRunner
from .analytics import Analytics

class Application:
    def __init__(self, store=None):
        self.store = store if store is not None else ReadingStore()
        self.importer = ImportService(CsvDecoder(), self.store)
        self.runner = JobRunner(JobRegistry(), self.importer)
        self.analytics = Analytics(self.store)

if __name__ == "__main__":
    app = Application()
    print(app.runner.run("J1", "station-a", ["A,10", "B,20"]))
    print(app.analytics.summary("station-a"))
