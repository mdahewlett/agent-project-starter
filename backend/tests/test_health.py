from fastapi.testclient import TestClient


def test_health_returns_public_contract_without_a_database(client: TestClient, monkeypatch) -> None:
    monkeypatch.setenv("APP_DATABASE_URL", "invalid://not-a-real-database")

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {"status": "ok"}


def test_health_cannot_be_used_as_a_mutation(client: TestClient) -> None:
    response = client.post("/api/health")

    assert response.status_code == 405
    assert response.headers["allow"] == "GET"


def test_health_contract_has_stable_operation_and_response_schema(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()
    operation = schema["paths"]["/api/health"]["get"]
    response_schema = operation["responses"]["200"]["content"]["application/json"]["schema"]
    health_schema = schema["components"]["schemas"]["HealthResponse"]

    assert operation["operationId"] == "getHealth"
    assert response_schema == {"$ref": "#/components/schemas/HealthResponse"}
    assert health_schema["required"] == ["status"]
    assert health_schema["properties"]["status"]["const"] == "ok"
