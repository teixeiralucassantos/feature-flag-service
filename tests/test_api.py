from fastapi.testclient import TestClient

from feature_flags.api import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_create_and_evaluate_full_rollout_flag():
    client.put("/flags/novo-checkout", json={"enabled": True, "rollout_percentage": 100.0})
    response = client.get("/flags/novo-checkout/evaluate", params={"user_id": "user-1"})
    assert response.status_code == 200
    assert response.json()["enabled"] is True


def test_evaluate_missing_flag_returns_404():
    response = client.get("/flags/nao-existe/evaluate", params={"user_id": "user-1"})
    assert response.status_code == 404


def test_evaluate_with_targeting_context():
    client.put("/flags/beta-feature", json={
        "enabled": True, "rollout_percentage": 0.0,
        "targeting_rules": [{"attribute": "time", "operator": "eq", "value": "qa"}],
    })
    response = client.post("/flags/beta-feature/evaluate", json={"user_id": "x", "context": {"time": "qa"}})
    assert response.json()["enabled"] is True
    assert response.json()["reason"] == "targeting_rule_matched"


def test_invalid_variant_weights_rejected():
    response = client.put("/flags/com-variantes", json={"variants": {"a": 30.0, "b": 30.0}})
    assert response.status_code == 400
