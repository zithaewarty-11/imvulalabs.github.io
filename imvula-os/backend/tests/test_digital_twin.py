from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def _register(email, org):
    r = client.post("/auth/register", json={"email": email, "password": "password123", "organisation_name": org})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}

def test_create_relationship():
    h = _register("dt1@test.com", "DT Org 1")
    a1 = client.post("/quantum/assets", json={"name": "Web", "asset_type": "website"}, headers=h).json()
    a2 = client.post("/quantum/assets", json={"name": "DB", "asset_type": "database"}, headers=h).json()
    r = client.post("/digital-twin/relationships", json={
        "source_asset_id": a1["id"], "target_asset_id": a2["id"],
        "relationship_type": "connects_to", "description": "Web to DB",
    }, headers=h)
    assert r.status_code == 201
    assert r.json()["relationship_type"] == "connects_to"

def test_cannot_relate_to_self():
    h = _register("dt2@test.com", "DT Org 2")
    a = client.post("/quantum/assets", json={"name": "Solo", "asset_type": "server"}, headers=h).json()
    r = client.post("/digital-twin/relationships", json={
        "source_asset_id": a["id"], "target_asset_id": a["id"], "relationship_type": "depends_on"
    }, headers=h)
    assert r.status_code == 400

def test_duplicate_relationship_rejected():
    h = _register("dt3@test.com", "DT Org 3")
    a1 = client.post("/quantum/assets", json={"name": "A", "asset_type": "website"}, headers=h).json()
    a2 = client.post("/quantum/assets", json={"name": "B", "asset_type": "server"}, headers=h).json()
    body = {"source_asset_id": a1["id"], "target_asset_id": a2["id"], "relationship_type": "hosts"}
    assert client.post("/digital-twin/relationships", json=body, headers=h).status_code == 201
    assert client.post("/digital-twin/relationships", json=body, headers=h).status_code == 409

def test_cross_org_relationship_blocked():
    h1 = _register("dt4@test.com", "DT Org 4")
    h2 = _register("dt5@test.com", "DT Org 5")
    a1 = client.post("/quantum/assets", json={"name": "A", "asset_type": "website"}, headers=h1).json()
    a2 = client.post("/quantum/assets", json={"name": "B", "asset_type": "server"}, headers=h2).json()
    r = client.post("/digital-twin/relationships", json={
        "source_asset_id": a1["id"], "target_asset_id": a2["id"], "relationship_type": "connects_to"
    }, headers=h1)
    assert r.status_code == 404

def test_graph_endpoint():
    h = _register("dt6@test.com", "DT Org 6")
    a1 = client.post("/quantum/assets", json={"name": "Web", "asset_type": "website"}, headers=h).json()
    a2 = client.post("/quantum/assets", json={"name": "API", "asset_type": "server"}, headers=h).json()
    client.post("/digital-twin/relationships", json={
        "source_asset_id": a1["id"], "target_asset_id": a2["id"], "relationship_type": "connects_to"
    }, headers=h)
    r = client.get("/digital-twin/graph", headers=h)
    assert r.status_code == 200
    assert len(r.json()["nodes"]) == 2
    assert len(r.json()["edges"]) == 1

def test_graph_isolated_between_orgs():
    h1 = _register("dt7@test.com", "DT Org 7")
    h2 = _register("dt8@test.com", "DT Org 8")
    client.post("/quantum/assets", json={"name": "X", "asset_type": "website"}, headers=h1)
    r = client.get("/digital-twin/graph", headers=h2)
    assert len(r.json()["nodes"]) == 0
