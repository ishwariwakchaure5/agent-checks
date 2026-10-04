class Detector:
    name = "detector"

    def fit(self, records):
        pass

    def score(self, record, mode):
        raise NotImplementedError

    def predict(self, record, mode):
        return 1 if self.score(record, mode) >= 0.5 else 0
