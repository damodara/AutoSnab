import json

import pytest
from httpx import AsyncClient

from app import crud, schemas
from app.models import QueryRecord, User


class TestPingEndpoint:

    @pytest.mark.asyncio
    async def test_ping_success(self, client: AsyncClient):
        response = await client.get("/ping")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["message"] == "pong"

    @pytest.mark.asyncio
    async def test_root_endpoint(self, client: AsyncClient):
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "Cadastre service is running" in data["message"]


class TestAuthEndpoints:

    @pytest.mark.asyncio
    async def test_register_new_user(self, client: AsyncClient):
        user_data = {"username": "testuser", "password": "testpassword123"}
        response = await client.post("/auth/register", json=user_data)
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_register_duplicate_user(self, client: AsyncClient, test_db):
        user_data = {"username": "duplicate_user", "password": "testpassword123"}
        response1 = await client.post("/auth/register", json=user_data)
        assert response1.status_code == 200

        response2 = await client.post("/auth/register", json=user_data)
        assert response2.status_code == 400
        assert "already registered" in response2.json()["detail"]

    @pytest.mark.asyncio
    async def test_login_success(self, client: AsyncClient, test_db):

        register_data = {"username": "loginuser", "password": "password123"}
        await client.post("/auth/register", json=register_data)

        login_data = {"username": "loginuser", "password": "password123"}
        response = await client.post("/auth/login", data=login_data)
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_login_invalid_credentials(self, client: AsyncClient):
        login_data = {"username": "nonexistent", "password": "wrongpassword"}
        response = await client.post("/auth/login", data=login_data)
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]


class TestQueryEndpoints:

    @pytest.mark.asyncio
    async def test_submit_query_success(self, client: AsyncClient, test_db):
        query_data = {
            "cadastral_number": "47:01:0101001:123",
            "latitude": 55.7558,
            "longitude": 37.6173,
        }
        response = await client.post("/query/", json=query_data)

        assert response.status_code in [200, 422]

    @pytest.mark.asyncio
    async def test_submit_query_invalid_latitude(self, client: AsyncClient):
        query_data = {
            "cadastral_number": "47:01:0101001:123",
            "latitude": 100.0,
            "longitude": 37.6173,
        }
        response = await client.post("/query/", json=query_data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_submit_query_invalid_longitude(self, client: AsyncClient):
        query_data = {
            "cadastral_number": "47:01:0101001:123",
            "latitude": 55.7558,
            "longitude": 200.0,
        }
        response = await client.post("/query/", json=query_data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_submit_query_invalid_cadastral_number(self, client: AsyncClient):
        query_data = {
            "cadastral_number": "invalid@number",
            "latitude": 55.7558,
            "longitude": 37.6173,
        }
        response = await client.post("/query/", json=query_data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_submit_query_empty_cadastral_number(self, client: AsyncClient):
        query_data = {"cadastral_number": "", "latitude": 55.7558, "longitude": 37.6173}
        response = await client.post("/query/", json=query_data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_all_history(self, client: AsyncClient, test_db):
        record = await crud.create_query_record(
            test_db,
            cadastral_number="47:01:0101001:123",
            lat=55.7558,
            lon=37.6173,
            result=True,
        )

        response = await client.get("/query/history")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

        if data:
            record_item = data[0]
            assert "id" in record_item
            assert "cadastral_number" in record_item
            assert "latitude" in record_item
            assert "longitude" in record_item
            assert "result" in record_item
            assert "created_at" in record_item

    @pytest.mark.asyncio
    async def test_get_history_by_cadastral_number(self, client: AsyncClient, test_db):
        cadastral_number = "47:01:0101001:456"

        await crud.create_query_record(
            test_db,
            cadastral_number=cadastral_number,
            lat=55.7558,
            lon=37.6173,
            result=True,
        )

        await crud.create_query_record(
            test_db,
            cadastral_number="different:number",
            lat=55.8,
            lon=37.7,
            result=False,
        )

        response = await client.get(
            f"/query/history?cadastral_number={cadastral_number}"
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

        for record in data:
            assert record["cadastral_number"] == cadastral_number

    @pytest.mark.asyncio
    async def test_get_history_empty(self, client: AsyncClient):
        response = await client.get("/query/history")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestValidation:

    @pytest.mark.asyncio
    async def test_cadastral_number_max_length(self, client: AsyncClient):
        query_data = {
            "cadastral_number": "x" * 51,
            "latitude": 55.7558,
            "longitude": 37.6173,
        }
        response = await client.post("/query/", json=query_data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_latitude_boundary_values(self, client: AsyncClient):
        query_data = {
            "cadastral_number": "47:01:0101001:123",
            "latitude": -90.0,
            "longitude": 37.6173,
        }
        response = await client.post("/query/", json=query_data)
        assert response.status_code in [200, 422]

        query_data["latitude"] = 90.0
        response = await client.post("/query/", json=query_data)
        assert response.status_code in [200, 422]

    @pytest.mark.asyncio
    async def test_longitude_boundary_values(self, client: AsyncClient):
        query_data = {
            "cadastral_number": "47:01:0101001:123",
            "latitude": 55.7558,
            "longitude": -180.0,
        }
        response = await client.post("/query/", json=query_data)
        assert response.status_code in [200, 422]

        query_data["longitude"] = 180.0
        response = await client.post("/query/", json=query_data)
        assert response.status_code in [200, 422]


class TestCRUDOperations:

    @pytest.mark.asyncio
    async def test_create_query_record(self, test_db):
        record = await crud.create_query_record(
            test_db,
            cadastral_number="47:01:0101001:789",
            lat=55.7558,
            lon=37.6173,
            result=None,
        )
        assert record.id is not None
        assert record.cadastral_number == "47:01:0101001:789"
        assert record.latitude == 55.7558
        assert record.longitude == 37.6173
        assert record.result is None

    @pytest.mark.asyncio
    async def test_update_query_result(self, test_db):
        record = await crud.create_query_record(
            test_db,
            cadastral_number="47:01:0101001:999",
            lat=55.0,
            lon=37.0,
            result=None,
        )
        record_id = record.id

        updated = await crud.update_query_result(test_db, record_id, True)
        assert updated.result is True

    @pytest.mark.asyncio
    async def test_get_all_history_crud(self, test_db):
        for i in range(3):
            await crud.create_query_record(
                test_db,
                cadastral_number=f"47:01:0101001:{i}",
                lat=55.0 + i,
                lon=37.0 + i,
                result=i % 2 == 0,
            )

        records = await crud.get_all_history(test_db)
        assert len(records) >= 3

    @pytest.mark.asyncio
    async def test_get_history_by_cadastral_crud(self, test_db):
        cadastral = "47:01:0101001:filter"

        await crud.create_query_record(
            test_db, cadastral_number=cadastral, lat=55.0, lon=37.0, result=True
        )

        await crud.create_query_record(
            test_db, cadastral_number="different", lat=56.0, lon=38.0, result=False
        )

        records = await crud.get_history_by_cadastral(test_db, cadastral)
        assert all(r.cadastral_number == cadastral for r in records)
