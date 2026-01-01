"""
End-to-end tests for the complete incident analysis flow.
"""
import pytest
from datetime import datetime, timedelta


@pytest.mark.e2e
def test_complete_incident_flow(client):
    """
    Test the complete flow:
    1. Ingest bundle with logs/alerts/metrics
    2. Verify incident created
    3. Verify timeline generated
    4. Verify hypotheses generated
    5. Verify postmortem created
    """
    # Step 1: Ingest a bundle
    bundle_data = {
        "incident_title": "API Gateway Performance Degradation",
        "incident_severity": "high",
        "started_at": datetime.now().isoformat(),
        "service": "api-gateway",
        "logs": [
            {
                "timestamp": datetime.now().isoformat(),
                "level": "ERROR",
                "message": "Database connection pool exhausted",
                "service": "api-gateway",
                "metadata": {}
            },
            {
                "timestamp": (datetime.now() + timedelta(minutes=1)).isoformat(),
                "level": "ERROR",
                "message": "Timeout waiting for database connection",
                "service": "api-gateway",
                "metadata": {}
            },
            {
                "timestamp": (datetime.now() + timedelta(minutes=2)).isoformat(),
                "level": "CRITICAL",
                "message": "HTTP 500 error rate spiking",
                "service": "api-gateway",
                "metadata": {}
            }
        ],
        "alerts": [
            {
                "timestamp": (datetime.now() + timedelta(seconds=30)).isoformat(),
                "title": "High API error rate",
                "description": "Error rate exceeded 5% threshold",
                "severity": "high",
                "source": "datadog",
                "service": "api-gateway",
                "tags": {}
            }
        ],
        "metrics": {
            "db_connection_pool_usage": [
                {
                    "timestamp": (datetime.now() + timedelta(minutes=i)).isoformat(),
                    "value": 70 + i * 5,
                    "labels": {}
                }
                for i in range(5)
            ],
            "http_error_rate": [
                {
                    "timestamp": (datetime.now() + timedelta(minutes=i)).isoformat(),
                    "value": 1 + i * 3,
                    "labels": {}
                }
                for i in range(5)
            ]
        }
    }

    response = client.post("/api/ingest/bundle", json=bundle_data)
    assert response.status_code == 200

    data = response.json()
    incident_id = data["incident_id"]
    assert incident_id is not None
    assert data["logs"] == 3
    assert data["alerts"] == 1
    assert data["metrics"] == 10

    # Step 2: Verify incident was created
    response = client.get(f"/api/incidents/{incident_id}")
    assert response.status_code == 200

    incident = response.json()
    assert incident["title"] == "API Gateway Performance Degradation"
    assert incident["severity"] == "high"
    assert incident["status"] in ["active", "investigating"]

    # Step 3: Verify timeline was generated
    response = client.get(f"/api/incidents/{incident_id}/timeline")
    assert response.status_code == 200

    timeline = response.json()
    assert len(timeline) > 0

    # Should have key events
    event_kinds = [e["kind"] for e in timeline]
    assert "first_symptom" in event_kinds or "alert" in event_kinds

    # Step 4: Verify hypotheses were generated
    response = client.get(f"/api/incidents/{incident_id}/hypotheses")
    assert response.status_code == 200

    hypotheses = response.json()
    assert len(hypotheses) > 0

    # Should be ranked
    for i in range(len(hypotheses) - 1):
        assert hypotheses[i]["rank"] <= hypotheses[i + 1]["rank"]

    # Top hypothesis should have high likelihood
    top_hypothesis = hypotheses[0]
    assert top_hypothesis["likelihood"] > 0.0
    assert top_hypothesis["title"] is not None
    assert top_hypothesis["source"] in ["rule", "ai", "manual"]

    # Given the DB connection errors, we should detect it
    hypothesis_titles = [h["title"].lower() for h in hypotheses]
    assert any("database" in title or "connection" in title for title in hypothesis_titles)

    # Step 5: Verify postmortem was generated
    response = client.get(f"/api/incidents/{incident_id}/postmortem")
    assert response.status_code == 200

    postmortem = response.json()
    assert postmortem["markdown"] is not None
    assert len(postmortem["markdown"]) > 100  # Should have substantial content
    assert postmortem["status"] == "draft"

    # Postmortem should contain key sections
    markdown = postmortem["markdown"].lower()
    assert "incident" in markdown or "postmortem" in markdown
    assert "timeline" in markdown or "root cause" in markdown


@pytest.mark.e2e
def test_demo_generation(client):
    """Test demo incident generation."""
    response = client.post("/api/demo/generate?count=2")
    assert response.status_code == 200

    data = response.json()
    assert data["count"] == 2
    assert len(data["incident_ids"]) == 2

    # Verify incidents were created
    for incident_id in data["incident_ids"]:
        response = client.get(f"/api/incidents/{incident_id}")
        assert response.status_code == 200

        incident = response.json()
        assert incident["id"] == incident_id


@pytest.mark.e2e
def test_incident_reanalysis(client):
    """Test reanalyzing an incident."""
    # First create a demo incident
    response = client.post("/api/demo/generate?count=1")
    assert response.status_code == 200

    incident_id = response.json()["incident_ids"][0]

    # Reanalyze it
    response = client.post(f"/api/incidents/{incident_id}/reanalyze")
    assert response.status_code == 200

    data = response.json()
    assert "message" in data
    assert data["timeline_events"] >= 0
    assert data["hypotheses"] >= 0


@pytest.mark.e2e
def test_add_note_to_incident(client):
    """Test adding a human note to an incident."""
    # Create demo incident
    response = client.post("/api/demo/generate?count=1")
    incident_id = response.json()["incident_ids"][0]

    # Add note
    note_data = {
        "note": "Team decided to roll back deployment",
        "timestamp": datetime.now().isoformat()
    }

    response = client.post(f"/api/incidents/{incident_id}/notes", json=note_data)
    assert response.status_code == 200

    # Verify note appears in timeline
    response = client.get(f"/api/incidents/{incident_id}/timeline")
    assert response.status_code == 200

    timeline = response.json()
    human_notes = [e for e in timeline if e["kind"] == "human_note"]
    assert len(human_notes) > 0
    assert any("roll back" in e["details"].lower() for e in human_notes)


@pytest.mark.e2e
def test_update_and_finalize_postmortem(client):
    """Test updating and finalizing a postmortem."""
    # Create demo incident
    response = client.post("/api/demo/generate?count=1")
    incident_id = response.json()["incident_ids"][0]

    # Get postmortem
    response = client.get(f"/api/incidents/{incident_id}/postmortem")
    assert response.status_code == 200
    original_markdown = response.json()["markdown"]

    # Update postmortem
    updated_markdown = original_markdown + "\n\n## Additional Notes\n\nManually added section."

    response = client.patch(
        f"/api/incidents/{incident_id}/postmortem",
        json={"markdown": updated_markdown}
    )
    assert response.status_code == 200

    postmortem = response.json()
    assert "Additional Notes" in postmortem["markdown"]
    assert postmortem["status"] == "draft"

    # Finalize postmortem
    response = client.post(f"/api/incidents/{incident_id}/postmortem/finalize")
    assert response.status_code == 200

    postmortem = response.json()
    assert postmortem["status"] == "final"


@pytest.mark.e2e
def test_recurring_patterns(client):
    """Test detection of recurring incident patterns."""
    # Generate multiple similar incidents
    for _ in range(3):
        response = client.post("/api/demo/generate?count=1")
        assert response.status_code == 200

    # Get patterns
    response = client.get("/api/patterns?min_occurrences=1")
    assert response.status_code == 200

    patterns = response.json()
    assert len(patterns) > 0

    # Each pattern should have required fields
    for pattern in patterns:
        assert "id" in pattern
        assert "fingerprint" in pattern
        assert "description" in pattern
        assert "occurrence_count" in pattern
        assert pattern["occurrence_count"] >= 1


@pytest.mark.e2e
def test_health_check(client):
    """Test API health check endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "healthy"
    assert "ai_provider" in data
    assert "database" in data
