import allure
import pytest

import config
from api.client import ApiClient
from api.models import ErrorResponse, LoginResponse, User

pytestmark = [pytest.mark.api, allure.feature("Auth API")]


@pytest.mark.smoke
@allure.title("Login with valid credentials returns tokens")
def test_login_success(api):
    response = api.login(config.API_USERNAME, config.API_PASSWORD)

    assert response.status_code == 200
    data = LoginResponse.model_validate(response.json())
    assert data.username == config.API_USERNAME


@allure.title("Login is rejected: {case}")
@pytest.mark.parametrize(
    ("case", "username", "password"),
    [
        pytest.param("wrong password", "emilys", "wrong", id="wrong-password"),
        pytest.param("unknown user", "no_such_user_123", "whatever", id="unknown-user"),
    ],
)
def test_login_invalid_credentials(api, case, username, password):
    response = api.login(username, password)

    assert response.status_code == 400
    assert ErrorResponse.model_validate(response.json()).message == "Invalid credentials"


@allure.title("Token gives access to the current user's profile")
def test_me_with_token(auth_api):
    response = auth_api.me()

    assert response.status_code == 200
    user = User.model_validate(response.json())
    assert user.username == config.API_USERNAME


@allure.title("Profile is closed without a token")
def test_me_without_token():
    client = ApiClient(config.API_BASE_URL)
    response = client.me()
    client.close()

    assert response.status_code == 401
    assert ErrorResponse.model_validate(response.json()).message == "Access Token is required"
