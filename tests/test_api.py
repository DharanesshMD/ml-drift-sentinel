"""API integration tests."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

class TestHealthEndpoint:
    def test_health_returns_200(self, client: TestClient):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data

class TestItemEndpoints:
    def test_create_item_requires_auth(self, client: TestClient):
        response = client.post("/api/v1/items/", json={"name": "test"})
        assert response.status_code == 403

    def test_create_item_with_auth(self, client: TestClient, auth_headers: dict):
        payload = {
            "name": "Test Item",
            "description": "A test item",
            "priority": 8
        }
        response = client.post("/api/v1/items/", json=payload, headers=auth_headers)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Item"
        assert "id" in data

    def test_list_items_pagination(self, client: TestClient, auth_headers: dict):
        # Create multiple items
        for i in range(5):
            client.post("/api/v1/items/", json={"name": f"Item {i}"}, headers=auth_headers)
        
        response = client.get("/api/v1/items/?page=1&page_size=3", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 3
        assert data["total"] == 5
        assert data["has_next"] is True

    def test_get_item_by_id(self, client: TestClient, auth_headers: dict):
        # Create item
        create_resp = client.post("/api/v1/items/", json={"name": "Find Me"}, headers=auth_headers)
        item_id = create_resp.json()["id"]
        
        # Get by ID
        get_resp = client.get(f"/api/v1/items/{item_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["name"] == "Find Me"

    def test_update_item(self, client: TestClient, auth_headers: dict):
        # Create item
        create_resp = client.post("/api/v1/items/", json={"name": "Original"}, headers=auth_headers)
        item_id = create_resp.json()["id"]
        
        # Update
        update_resp = client.put(
            f"/api/v1/items/{item_id}",
            json={"name": "Updated"},
            headers=auth_headers
        )
        assert update_resp.status_code == 200
        assert update_resp.json()["name"] == "Updated"

    def test_delete_item(self, client: TestClient, auth_headers: dict):
        # Create and delete
        create_resp = client.post("/api/v1/items/", json={"name": "To Delete"}, headers=auth_headers)
        item_id = create_resp.json()["id"]
        
        delete_resp = client.delete(f"/api/v1/items/{item_id}", headers=auth_headers)
        assert delete_resp.status_code == 204
        
        # Verify deletion
        get_resp = client.get(f"/api/v1/items/{item_id}")
        assert get_resp.status_code == 404
