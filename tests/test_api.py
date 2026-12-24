USER = {"X-User-Id": "u1"}
LANDMARKS = {"file": ("a.json", b"[]", "application/json")}


def recognize(client, language="SSL", **extra):
    return client.post("/api/v1/recognition/predict", files=LANDMARKS,
                       data={"language": language, "consent": "true"} | extra)


def translate(client, glosses, confidence=0.9, language="SSL"):
    tokens = [{"gloss": g, "confidence": confidence, "order": i} for i, g in enumerate(glosses)]
    return client.post("/api/v1/translation", json={"language": language, "tokens": tokens[::-1]})


def test_health_and_languages(client):
    assert client.get("/api/v1/health").json()["success"]
    assert [x["code"] for x in client.get("/api/v1/languages").json()["data"]] == ["SSL", "ASL", "IS"]


def test_invalid_language(client):
    assert recognize(client, "BSL").status_code == 422


def test_language_separation(client):
    signs = client.get("/api/v1/dictionary?language=ASL").json()["data"]
    assert signs and {s["language"] for s in signs} == {"ASL"}
    response = client.post("/api/v1/practice/evaluate", headers=USER, files=LANDMARKS,
                           data={"language": "SSL", "sign_id": signs[0]["id"], "consent": "true"})
    assert response.json()["error"]["code"] == "language_mismatch"


def test_demo_is_labelled(client):
    data = recognize(client).json()["data"]
    assert data["is_demo"] and data["model_status"] == "not_connected"


def test_missing_model_in_production(production):
    response = recognize(production)
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "model_unavailable"


def test_consent_and_file_checks(client):
    assert recognize(client, consent="false").status_code == 403
    bad = client.post("/api/v1/recognition/predict", data={"language": "SSL", "consent": "true"},
                      files={"file": ("a.mp4", b"not a video", "video/mp4")})
    assert bad.status_code == 415


def test_context_translation(client):
    data = translate(client, ["ME", "NEED", "DOCTOR"]).json()["data"]
    assert data["translation_ar"] == "أحتاج إلى طبيب."
    assert data["method"] == "context_rule"


def test_uncertain_is_not_translated(client):
    data = translate(client, ["ME", "NEED"], confidence=0.2).json()["data"]
    assert data["translation_ar"] is None and len(data["uncertain_tokens"]) == 2


def test_practice_never_invents_score(client):
    sign = client.get("/api/v1/dictionary?language=SSL").json()["data"][0]
    data = client.post("/api/v1/practice/evaluate", headers=USER, files=LANDMARKS,
                       data={"language": "SSL", "sign_id": sign["id"], "consent": "true"}).json()["data"]
    assert data["score"] is None and data["status"] == "demo"


def test_progress_and_conversations(client):
    lesson = client.get("/api/v1/lessons?language=SSL").json()["data"][0]
    body = {"kind": "lesson_completed", "item_id": lesson["id"]}
    for _ in range(2):
        data = client.post("/api/v1/progress", json=body, headers=USER).json()["data"]
    assert data["completed_lessons"] == [lesson["id"]]
    cid = client.post("/api/v1/conversations", json={"language": "SSL"}, headers=USER).json()["data"]["id"]
    for text in ("أولى", "ثانية"):
        client.post(f"/api/v1/conversations/{cid}/messages", headers=USER, json={"sender": "signer", "text": text})
    url = f"/api/v1/conversations/{cid}"
    assert [m["text"] for m in client.get(url, headers=USER).json()["data"]["messages"]] == ["أولى", "ثانية"]
    assert client.get(url, headers={"X-User-Id": "other"}).status_code == 404


def test_emergency(client):
    assert len(client.get("/api/v1/emergency/phrases?language=IS").json()["data"]) == 4


def test_web_app_is_served(client):
    page = client.get("/")
    assert page.status_code == 200 and "Sign Bridge" in page.text


def test_letter_reference_is_served(client):
    assert client.get("/refs/A.png").status_code == 200


def test_learn_images_are_served(client):
    for name in ("chart", "arrows", "cover"):
        assert client.get(f"/refs/{name}.jpg").status_code == 200
