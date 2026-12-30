"""API tests: health, institution analysis, comparison and inference."""


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["dataset_rows"] == 5000
    assert body["model"] in {"lexicon", "bilstm", "bert"}


def test_institution_search(client):
    resp = client.get("/analysis/institutions", params={"limit": 10})
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) <= 10
    assert {"id", "name", "review_count"} <= set(items[0])


def test_single_institution_analysis(client):
    inst = client.get("/analysis/institutions").json()[0]
    resp = client.get(f"/analysis/{inst['id']}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["institution_id"] == inst["id"]
    assert body["total_reviews"] > 0
    assert body["overall"]["total"] == body["total_reviews"]
    assert body["aspects"], "expected aspect rows"
    for row in body["aspects"]:
        assert row["total"] == row["positive"] + row["negative"] + row["neutral"]


def test_unknown_institution_404(client):
    assert client.get("/analysis/NOPE").status_code == 404


def test_compare_two_institutions(client):
    ids = [i["id"] for i in client.get("/analysis/institutions", params={"limit": 2}).json()]
    resp = client.get(f"/analysis/compare/{','.join(ids)}")
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["institutions"]) == 2
    assert body["aspects"]
    for rows in body["data"].values():
        assert len(rows) == len(body["aspects"])


def test_compare_requires_two_or_three(client):
    only_one = client.get("/analysis/institutions", params={"limit": 1}).json()[0]["id"]
    assert client.get(f"/analysis/compare/{only_one}").status_code == 400

    ids = [i["id"] for i in client.get("/analysis/institutions", params={"limit": 4}).json()]
    assert client.get(f"/analysis/compare/{','.join(ids)}").status_code == 400


def test_review_prediction(client):
    text = "The faculty are supportive but the hostel rooms need maintenance."
    resp = client.post("/reviews/predict", json={"text": text})
    assert resp.status_code == 200
    body = resp.json()
    assert body["model"] == "lexicon"
    aspects = {p["aspect"] for p in body["predictions"]}
    assert {"Faculty", "Hostel"} <= aspects
    sentiments = {p["aspect"]: p["sentiment"] for p in body["predictions"]}
    assert sentiments["Faculty"] == "Positive"
    assert sentiments["Hostel"] == "Negative"
    for p in body["predictions"]:
        assert p["sentiment"] in {"Positive", "Negative", "Neutral"}
        assert 0.0 <= p["confidence"] <= 1.0


def test_auth_required_for_submit(client):
    resp = client.post("/reviews/submit", json={"text": "Great teaching and labs."})
    assert resp.status_code in {401, 503}
