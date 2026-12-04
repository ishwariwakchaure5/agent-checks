import time

from .detectors.base import PARSED
from .metrics import f1_gain, prf
from .report import MIN_SUPPORT


def gain_rows(check, rows):
    # one row per (mode, system): the check's F1 against flagging every trace
    out = []
    for mode in check.modes:
        for system in PARSED:
            sub = [r for r in rows if r.system == system]
            y_true = [r.labels[mode] for r in sub]
            if sum(y_true) < MIN_SUPPORT:
                continue

            start = time.time()
            y_pred = [check.predict(r, mode) for r in sub]
            ms = (time.time() - start) * 1000 / len(sub)

            flag_all = [1] * len(sub)
            gain = f1_gain(y_true, y_pred, flag_all)
            out.append(
                {
                    "detector": check.name,
                    "mode": mode,
                    "system": system,
                    "f1": prf(y_true, y_pred)["f1"],
                    "flag_all": prf(y_true, flag_all)["f1"],
                    "diff": gain["diff"],
                    "low": gain["low"],
                    "high": gain["high"],
                    "verdict": gain["verdict"],
                    "ms": ms,
                }
            )
    return out
