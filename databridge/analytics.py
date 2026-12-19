class Analytics:
    def __init__(self, store):
        self.store = store

    def summary(self, source):
        rows = [r for r in self.store.all() if r.source == source]
        return {"count": len(rows), "total": sum(r.value for r in rows)}
