import random

from agentchecks.metrics import MIN_GAIN, bootstrap_f1, f1_gain, per_system, prf


def test_perfect_prediction():
    y = [1, 0, 1, 1, 0]
    r = prf(y, y)
    assert r["f1"] == 1.0
    assert r["precision"] == 1.0
    assert r["recall"] == 1.0
    assert r["support"] == 3
    assert r["n"] == 5


def test_all_zero_prediction():
    y_true = [1, 0, 1, 0]
    r = prf(y_true, [0, 0, 0, 0])
    assert r["f1"] == 0.0
    assert r["precision"] == 0.0
    assert r["recall"] == 0.0
    assert r["support"] == 2
    assert bootstrap_f1(y_true, [0, 0, 0, 0], n=50) == (0.0, 0.0)


def test_no_positives_at_all():
    assert prf([0, 0, 0], [0, 0, 0])["f1"] == 0.0
    assert bootstrap_f1([0, 0, 0], [1, 1, 1], n=50) == (0.0, 0.0)


def test_ci_contains_point_estimate():
    y_true = [1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0] * 4
    y_pred = [1, 1, 1, 1, 0, 0, 1, 0, 0, 0, 0, 0] * 4
    point = prf(y_true, y_pred)["f1"]
    low, high = bootstrap_f1(y_true, y_pred, n=400)
    assert low <= point <= high
    assert 0.0 <= low <= high <= 1.0


def test_per_system_keys_and_isolation():
    y_true = [1, 0, 1, 0, 1, 1]
    y_pred = [1, 0, 0, 0, 1, 1]
    systems = ["a", "a", "a", "b", "b", "b"]
    out = per_system(y_true, y_pred, systems, n=100)
    assert set(out) == {"a", "b", "pooled"}
    assert out["a"]["n"] == 3
    assert out["b"]["n"] == 3
    assert out["pooled"]["n"] == 6
    assert out["a"]["support"] + out["b"]["support"] == out["pooled"]["support"]
    for row in out.values():
        assert len(row["ci"]) == 2


def test_identical_predictions_give_no_gain():
    y_true = [1, 0, 1, 1, 0, 1, 0, 0] * 5
    pred = [1, 0, 1, 0, 0, 1, 1, 0] * 5
    out = f1_gain(y_true, pred, pred, n=100)
    assert out["diff"] == 0.0
    assert out["verdict"] == "no gain"
    assert out["low"] <= 0.0 <= out["high"]


def test_clearly_better_predictor_gives_gain():
    rng = random.Random(7)
    y_true = [1 if rng.random() < 0.4 else 0 for _ in range(200)]
    # A is right 95% of the time, B only 60%
    good = [t if rng.random() < 0.95 else 1 - t for t in y_true]
    weak = [t if rng.random() < 0.60 else 1 - t for t in y_true]
    out = f1_gain(y_true, good, weak, n=300)
    assert out["diff"] >= MIN_GAIN
    assert out["low"] > 0
    assert out["verdict"] == "gain"


def test_same_seed_gives_the_same_answer():
    y_true = [1, 0, 1, 1, 0, 1, 0, 0] * 10
    a = [1, 0, 1, 1, 0, 0, 0, 0] * 10
    b = [1, 1, 0, 1, 0, 1, 1, 0] * 10
    first = f1_gain(y_true, a, b, n=120, seed=3)
    assert first == f1_gain(y_true, a, b, n=120, seed=3)
    assert first != f1_gain(y_true, a, b, n=120, seed=4)
