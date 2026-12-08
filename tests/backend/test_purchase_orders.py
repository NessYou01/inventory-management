"""
Tests for purchase order API endpoints.
"""
import pytest

pytestmark = pytest.mark.usefixtures("reset_mutable_state")


def make_po(backlog_item_id="1", **overrides):
    """Build a valid purchase order request body."""
    return {
        "backlog_item_id": backlog_item_id,
        "supplier_name": "Acme Components",
        "quantity": 350,
        "unit_cost": 12.5,
        "expected_delivery_date": "2026-12-20",
        "notes": "Expedite",
        **overrides,
    }


class TestPurchaseOrderEndpoints:
    """Test suite for purchase-order-related endpoints."""

    def test_create_purchase_order(self, client):
        """Test creating a PO returns the stored record."""
        response = client.post("/api/purchase-orders", json=make_po())
        assert response.status_code == 201

        po = response.json()
        assert isinstance(po["id"], str) and po["id"]
        assert po["backlog_item_id"] == "1"
        assert po["supplier_name"] == "Acme Components"
        assert po["quantity"] == 350
        assert abs(po["unit_cost"] - 12.5) < 0.01
        assert po["expected_delivery_date"] == "2026-12-20"
        assert po["status"] == "pending"
        assert po["notes"] == "Expedite"
        assert "-" in po["created_date"]

    def test_get_purchase_order_by_backlog_item(self, client):
        """Test fetching a PO by its backlog item id."""
        created = client.post("/api/purchase-orders", json=make_po()).json()

        response = client.get("/api/purchase-orders/1")
        assert response.status_code == 200
        assert response.json()["id"] == created["id"]

    def test_get_nonexistent_purchase_order(self, client):
        """Test fetching a PO for an item without one returns 404."""
        response = client.get("/api/purchase-orders/nonexistent-999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_create_purchase_order_unknown_backlog_item(self, client):
        """Test a PO for a missing backlog item is rejected with 404."""
        response = client.post("/api/purchase-orders", json=make_po("nonexistent-999"))
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_create_duplicate_purchase_order(self, client):
        """Test a second PO for the same backlog item is rejected with 409."""
        client.post("/api/purchase-orders", json=make_po())
        response = client.post("/api/purchase-orders", json=make_po())
        assert response.status_code == 409
        assert "detail" in response.json()

    @pytest.mark.parametrize("overrides", [
        {"quantity": 0},
        {"unit_cost": 0},
        {"unit_cost": -5},
        {"supplier_name": "  "},
        {"expected_delivery_date": "next week"},
    ])
    def test_create_purchase_order_invalid_payload(self, client, overrides):
        """Test invalid PO payloads are rejected with 422."""
        response = client.post("/api/purchase-orders", json=make_po(**overrides))
        assert response.status_code == 422

    def test_backlog_reflects_purchase_order(self, client):
        """Test backlog items expose the id of their purchase order."""
        before = {b["id"]: b for b in client.get("/api/backlog").json()}
        assert before["1"]["purchase_order_id"] is None
        assert before["1"]["has_purchase_order"] is False

        po = client.post("/api/purchase-orders", json=make_po()).json()

        after = {b["id"]: b for b in client.get("/api/backlog").json()}
        assert after["1"]["purchase_order_id"] == po["id"]
        assert after["1"]["has_purchase_order"] is True
