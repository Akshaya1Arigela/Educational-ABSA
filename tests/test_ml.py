"""Unit tests for the ML layer (no network, no checkpoints required)."""


def test_detect_aspects(client):  # noqa: ARG001 - triggers sys.path setup
    from app.ml.predictor import detect_aspects

    assert "Faculty" in detect_aspects("The professors are very supportive.")
    assert "Fees" in detect_aspects("The tuition fee structure is reasonable.")
    assert "Transportation" in detect_aspects("Bus services help students commute.")
    # nothing detected -> falls back to a default aspect
    assert detect_aspects("hello world") == ["Academics"]


def test_negation_flips_sentiment(client):  # noqa: ARG001
    from app.ml.predictor import predict_review

    _, positive = predict_review("Faculty members are supportive and helpful.")
    pos = {p.aspect: p.sentiment for p in positive}
    assert pos["Faculty"] == "Positive"

    _, negative = predict_review("Faculty support is not helpful and very poor.")
    neg = {p.aspect: p.sentiment for p in negative}
    assert neg["Faculty"] == "Negative"


def test_multi_aspect_review(client):  # noqa: ARG001
    from app.ml.predictor import predict_review

    text = "Great labs and canteen food, but the fees are too high."
    _, preds = predict_review(text)
    aspects = {p.aspect for p in preds}
    assert "Infrastructure" in aspects
    assert "Canteen" in aspects
    assert "Fees" in aspects


def test_default_predictor_is_lexicon(client):  # noqa: ARG001
    from app.ml.predictor import get_predictor

    assert get_predictor().name == "lexicon"
