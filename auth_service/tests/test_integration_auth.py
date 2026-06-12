from httpx import AsyncClient


class TestAuthScenarios:
    """BPMN-сценарии использования Auth Service"""

    # === ПОЗИТИВНЫЙ СЦЕНАРИЙ ===

    async def test_user_can_register_and_login(self, async_client: AsyncClient):
        """
        Сценарий: Пользователь регистрируется и получает доступ к профилю
        """
        # 1. Регистрация
        register_response = await async_client.post(
            "/api/v1/auth/register",
            json={"email": "user@example.com", "password": "Test123"}
        )
        assert register_response.status_code == 201
        token = register_response.json()["access_token"]

        # 2. Логин
        login_response = await async_client.post(
            "/api/v1/auth/login",
            data={"username": "user@example.com", "password": "Test123"}
        )
        assert login_response.status_code == 200

        # 3. Получение профиля
        me_response = await async_client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert me_response.status_code == 200
        assert me_response.json()["email"] == "user@example.com"

    # === НЕГАТИВНЫЕ СЦЕНАРИИ ===

    async def test_user_cannot_register_with_duplicate_email(self, async_client: AsyncClient):
        """
        Сценарий: Попытка регистрации с уже существующим email
        Ожидаемый результат: 409 Conflict
        """
        # Первая регистрация
        await async_client.post(
            "/api/v1/auth/register",
            json={"email": "duplicate@example.com", "password": "Test123"}
        )

        # Повторная регистрация
        response = await async_client.post(
            "/api/v1/auth/register",
            json={"email": "duplicate@example.com", "password": "Test123"}
        )

        assert response.status_code == 409
        assert "already exists" in response.json()["detail"]

    async def test_user_cannot_login_with_wrong_password(self, async_client: AsyncClient):
        """
        Сценарий: Попытка входа с неверным паролем
        Ожидаемый результат: 401 Unauthorized
        """
        # Регистрация
        await async_client.post(
            "/api/v1/auth/register",
            json={"email": "wrongpass@example.com", "password": "Test123"}
        )

        # Логин с неверным паролем
        response = await async_client.post(
            "/api/v1/auth/login",
            data={"username": "wrongpass@example.com", "password": "Wrong456"}
        )

        assert response.status_code == 401
        assert "Invalid" in response.json()["detail"]

    async def test_user_cannot_access_profile_without_token(self, async_client: AsyncClient):
        """
        Сценарий: Доступ к профилю без JWT токена
        Ожидаемый результат: 401 Unauthorized
        """
        response = await async_client.get("/api/v1/auth/me")

        assert response.status_code == 401
        assert "Missing" in response.json()["detail"]

    async def test_user_cannot_access_profile_with_invalid_token(self, async_client: AsyncClient):
        """
        Сценарий: Доступ к профилю с неверным токеном
        Ожидаемый результат: 401 Unauthorized
        """
        response = await async_client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid.token.here"}
        )

        assert response.status_code == 401

    # === ВАЛИДАЦИОННЫЕ СЦЕНАРИИ ===

    async def test_register_with_invalid_email_format(self, async_client: AsyncClient):
        """
        Сценарий: Регистрация с неверным форматом email
        Ожидаемый результат: 422 Validation Error
        """
        response = await async_client.post(
            "/api/v1/auth/register",
            json={"email": "not-an-email", "password": "Test123"}
        )

        assert response.status_code == 422

    async def test_register_with_weak_password(self, async_client: AsyncClient):
        """
        Сценарий: Регистрация со слабым паролем (без цифр и заглавных)
        Ожидаемый результат: 422 Validation Error
        """
        response = await async_client.post(
            "/api/v1/auth/register",
            json={"email": "user@example.com", "password": "weak"}
        )

        assert response.status_code == 422

    async def test_register_missing_password(self, async_client: AsyncClient):
        """
        Сценарий: Регистрация без поля password
        Ожидаемый результат: 422 Validation Error
        """
        response = await async_client.post(
            "/api/v1/auth/register",
            json={"email": "user@example.com"}
        )

        assert response.status_code == 422

    async def test_login_nonexistent_user(self, async_client: AsyncClient):
        """
        Сценарий: Логин несуществующего пользователя
        Ожидаемый результат: 401 Unauthorized
        """
        response = await async_client.post(
            "/api/v1/auth/login",
            data={"username": "nonexistent@example.com", "password": "Test123"}
        )

        assert response.status_code == 401
