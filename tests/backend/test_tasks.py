"""
Tests for task API endpoints.
"""
import pytest

pytestmark = pytest.mark.usefixtures("reset_mutable_state")

VALID_TASK = {"title": "Restock sensors", "priority": "high", "dueDate": "2026-12-31"}


class TestTasksEndpoints:
    """Test suite for task-related endpoints."""

    def test_get_all_tasks(self, client):
        """Test getting all tasks returns a list."""
        response = client.get("/api/tasks")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_create_task(self, client):
        """Test creating a task returns it with id and pending status."""
        response = client.post("/api/tasks", json=VALID_TASK)
        assert response.status_code == 201

        task = response.json()
        assert isinstance(task["id"], str) and task["id"]
        assert task["title"] == "Restock sensors"
        assert task["priority"] == "high"
        assert task["dueDate"] == "2026-12-31"
        assert task["status"] == "pending"

    def test_created_task_is_listed_first(self, client):
        """Test new tasks appear at the start of the list."""
        client.post("/api/tasks", json={**VALID_TASK, "title": "First"})
        created = client.post("/api/tasks", json={**VALID_TASK, "title": "Second"}).json()

        tasks = client.get("/api/tasks").json()
        assert tasks[0]["id"] == created["id"]

    def test_create_task_ids_are_unique(self, client):
        """Test each created task gets a distinct id."""
        ids = {client.post("/api/tasks", json=VALID_TASK).json()["id"] for _ in range(3)}
        assert len(ids) == 3

    def test_create_task_strips_title(self, client):
        """Test surrounding whitespace is removed from the title."""
        task = client.post("/api/tasks", json={**VALID_TASK, "title": "  Padded  "}).json()
        assert task["title"] == "Padded"

    @pytest.mark.parametrize("payload", [
        {**VALID_TASK, "title": "   "},
        {**VALID_TASK, "priority": "urgent"},
        {**VALID_TASK, "dueDate": "31/12/2026"},
        {"priority": "low", "dueDate": "2026-12-31"},
    ])
    def test_create_task_invalid_payload(self, client, payload):
        """Test invalid task payloads are rejected with 422."""
        response = client.post("/api/tasks", json=payload)
        assert response.status_code == 422

    def test_toggle_task(self, client):
        """Test PATCH flips status between pending and completed."""
        task_id = client.post("/api/tasks", json=VALID_TASK).json()["id"]

        first = client.patch(f"/api/tasks/{task_id}")
        assert first.status_code == 200
        assert first.json()["status"] == "completed"

        second = client.patch(f"/api/tasks/{task_id}")
        assert second.json()["status"] == "pending"

    def test_delete_task(self, client):
        """Test deleting a task removes it from the list."""
        task_id = client.post("/api/tasks", json=VALID_TASK).json()["id"]

        response = client.delete(f"/api/tasks/{task_id}")
        assert response.status_code == 200
        assert response.json()["id"] == task_id

        ids = [t["id"] for t in client.get("/api/tasks").json()]
        assert task_id not in ids

    @pytest.mark.parametrize("method", ["patch", "delete"])
    def test_nonexistent_task(self, client, method):
        """Test toggling or deleting an unknown task returns 404."""
        response = getattr(client, method)("/api/tasks/nonexistent-999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
