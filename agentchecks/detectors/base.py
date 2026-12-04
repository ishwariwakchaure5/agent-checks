from ..trace import parse, usable

# the systems the trace parser can split into turns
PARSED = ("AG2", "ChatDev", "Magentic", "MetaGPT")


def has_any(text, phrases):
    for phrase in phrases:
        if phrase in text:
            return True
    return False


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


class TurnDetector(Detector):
    """A fixed rule over parsed turns. Traces the parser cannot split never fire."""

    def covers(self, system):
        return system in PARSED

    def fires(self, turns):
        raise NotImplementedError

    def score(self, record, mode):
        if not usable(record):
            return 0.0
        return 1.0 if self.fires(parse(record)) else 0.0
