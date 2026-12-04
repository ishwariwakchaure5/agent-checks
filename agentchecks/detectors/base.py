class Detector:
    name = "detector"
    modes = None  # the mode ids this detector is for; None means every mode

    def fit(self, records):
        pass

    def score(self, record, mode):
        raise NotImplementedError

    def covers(self, system):
        return True

    def predict(self, record, mode):
        return 1 if self.score(record, mode) >= 0.5 else 0
