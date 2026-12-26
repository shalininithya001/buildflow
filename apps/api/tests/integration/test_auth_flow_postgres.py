from fastapi.testclient import TestClient

from buildflow.main import app


def test_complete_authentication_flow(integration_email):
    email = integration_email()
    password = "StrongTestPassword123!"

    with TestClient(app) as client:
        # 1. Register
        register_response = client.post(
            "/auth/register",
            json={
                "full_name": "Integration Flow User",
                "email": email,
                "password": password,
            },
        )

        assert register_response.status_code == 201
        registered_user = register_response.json()

        assert registered_user["email"] == email
        assert registered_user["full_name"] == "Integration Flow User"

        # 2. Login
        login_response = client.post(
            "/auth/login",
            json={
                "email": email,
                "password": password,
            },
        )

        assert login_response.status_code == 200
        login_data = login_response.json()

        assert login_data["access_token"]
        assert login_data["token_type"] == "bearer"
        assert login_data["user"]["email"] == email

        old_refresh_token = client.cookies.get("refresh_token")
        assert old_refresh_token is not None

        # 3. Access protected profile
        access_token = login_data["access_token"]

        profile_response = client.get(
            "/users/me",
            headers={"Authorization": f"Bearer {access_token}"},
        )

        assert profile_response.status_code == 200
        assert profile_response.json()["email"] == email

        # 4. Refresh token
        refresh_response = client.post("/auth/refresh")

        assert refresh_response.status_code == 200
        refreshed_data = refresh_response.json()

        assert refreshed_data["access_token"]

        refreshed_profile_response = client.get(
            "/users/me",
            headers={"Authorization": f"Bearer {refreshed_data['access_token']}"},
        )

        assert refreshed_profile_response.status_code == 200

        new_refresh_token = client.cookies.get("refresh_token")

        assert new_refresh_token is not None
        assert new_refresh_token != old_refresh_token

        # 5. Verify old token cannot be reused.
        # Use a separate client so its cookie deletion
        # does not affect the main client's new token.
        with TestClient(
            app,
            cookies={"refresh_token": old_refresh_token},
        ) as old_token_client:
            old_token_response = old_token_client.post("/auth/refresh")

            assert old_token_response.status_code == 401

        # 6. Logout using the main client's new refresh token.
        logout_response = client.post("/auth/logout")

        assert logout_response.status_code == 200
        assert logout_response.json()["message"] == ("Logged out successfully")

        # 7. Verify the logged-out token cannot be reused.
        with TestClient(
            app,
            cookies={"refresh_token": new_refresh_token},
        ) as revoked_token_client:
            revoked_response = revoked_token_client.post("/auth/refresh")

            assert revoked_response.status_code == 401
