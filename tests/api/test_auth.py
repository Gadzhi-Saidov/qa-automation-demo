import allure
import pytest
from allure import severity_level as S

import config
from api.client import ApiClient
from api.models import ErrorResponse, LoginResponse, User

pytestmark = [
    pytest.mark.api,
    allure.epic("API"),
    allure.feature("Auth"),
    allure.tag("api", "auth"),
]


@pytest.mark.smoke
@allure.story("[POST] /auth/login")
@allure.title("Base positive check: login returns tokens")
@allure.severity(S.BLOCKER)
@allure.tag("smoke")
@allure.description("Valid credentials give 200, an access token and a refresh token.")
def test_login_success(api):
    response = api.login(config.API_USERNAME, config.API_PASSWORD)

    with allure.step("Check status and contract"):
        assert response.status_code == 200
        data = LoginResponse.model_validate(response.json())
    with allure.step("Check the token belongs to the user"):
        assert data.username == config.API_USERNAME


@allure.story("[POST] /auth/login")
@allure.title("Login is rejected: {case}")
@allure.severity(S.CRITICAL)
@allure.tag("security")
@allure.description("Negative check: wrong credentials give 400 and no tokens.")
@pytest.mark.parametrize(
    ("case", "username", "password"),
    [
        pytest.param("wrong password", "emilys", "wrong", id="wrong-password"),
        pytest.param("unknown user", "no_such_user_123", "whatever", id="unknown-user"),
    ],
)
def test_login_invalid_credentials(api, case, username, password):
    response = api.login(username, password)

    with allure.step("Check 400 and error message"):
        assert response.status_code == 400
        assert ErrorResponse.model_validate(response.json()).message == "Invalid credentials"


@allure.story("[GET] /auth/me")
@allure.title("Base positive check: profile with a valid token")
@allure.severity(S.CRITICAL)
@allure.description("A Bearer token gives access to the current user's profile.")
def test_me_with_token(auth_api):
    response = auth_api.me()

    with allure.step("Check status, contract and user"):
        assert response.status_code == 200
        assert User.model_validate(response.json()).username == config.API_USERNAME


@allure.story("[GET] /auth/me")
@allure.title("Profile is closed without a token")
@allure.severity(S.CRITICAL)
@allure.tag("security")
@allure.description("Negative check: no token gives 401 with a clear message.")
def test_me_without_token():
    client = ApiClient(config.API_BASE_URL)
    response = client.me()
    client.close()

    with allure.step("Check 401 and error message"):
        assert response.status_code == 401
        assert ErrorResponse.model_validate(response.json()).message == "Access Token is required"
