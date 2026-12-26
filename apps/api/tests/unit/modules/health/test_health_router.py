from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from buildflow.modules.health import router as health_router_module
from buildflow.modules.health.router import router as health_router


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(health_router)

    return TestClient(app)


def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to BuildFlow API",
        "status": "running",
    }


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "buildflow-api",
    }


def test_readiness_endpoint_when_database_connected(
    client,
    monkeypatch,
):
    connection = MagicMock()
    connection_context = MagicMock()
    connection_context.__enter__.return_value = connection

    monkeypatch.setattr(
        health_router_module.engine,
        "connect",
        lambda: connection_context,
    )

    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "service": "buildflow-api",
        "database": "connected",
    }

    connection.execute.assert_called_once()


def test_readiness_endpoint_when_database_unavailable(
    client,
    monkeypatch,
):
    connection_context = MagicMock()
    connection_context.__enter__.side_effect = OperationalError(
        "SELECT 1",
        {},
        Exception("Database connection failed"),
    )

    monkeypatch.setattr(
        health_router_module.engine,
        "connect",
        lambda: connection_context,
    )

    response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json()["detail"] == ("Database is currently unavailable")
