import pytest
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

from buildflow.core.exception_handlers import (
    app_exception_handler,
    http_exception_handler,
    unexpected_exception_handler,
    validation_exception_handler,
)
from buildflow.core.exceptions import (
    AppException,
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
)


class RequestPayload(BaseModel):
    name: str


@pytest.fixture
def client():
    app = FastAPI()

    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unexpected_exception_handler)

    @app.get("/application-error")
    def application_error():
        raise InvalidCredentialsError()

    @app.get("/duplicate-email")
    def duplicate_email():
        raise EmailAlreadyRegisteredError()

    @app.get("/http-error")
    def http_error():
        raise HTTPException(
            status_code=403,
            detail="Access denied",
        )

    @app.post("/validation-error")
    def validation_error(payload: RequestPayload):
        return payload

    @app.get("/unexpected-error")
    def unexpected_error():
        raise RuntimeError("Internal database details")

    return TestClient(app, raise_server_exceptions=False)


def test_invalid_credentials_response(client):
    response = client.get("/application-error")

    assert response.status_code == 401
    assert response.json()["success"] is False
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"
    assert response.json()["error"]["message"] == "Invalid email or password"
    assert response.headers["www-authenticate"] == "Bearer"


def test_duplicate_email_response(client):
    response = client.get("/duplicate-email")

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EMAIL_ALREADY_REGISTERED"


def test_http_exception_response(client):
    response = client.get("/http-error")

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "HTTP_403"
    assert response.json()["error"]["message"] == "Access denied"


def test_validation_exception_response(client):
    response = client.post("/validation-error", json={})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert response.json()["error"]["message"] == "Request validation failed"
    assert len(response.json()["error"]["details"]) > 0


def test_unexpected_exception_response(client):
    response = client.get("/unexpected-error")

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_SERVER_ERROR"
    assert response.json()["error"]["message"] == "An unexpected error occurred"
    assert "Internal database details" not in response.text
