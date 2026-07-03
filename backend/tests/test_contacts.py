import pytest
from httpx import AsyncClient


class TestCreateContact:
    @pytest.mark.asyncio
    async def test_create_contact_success(self, client: AsyncClient, sample_contact_data):
        response = await client.post("/api/v1/contacts", json=sample_contact_data)
        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Contact created successfully"
        assert data["data"]["name"] == sample_contact_data["name"]
        assert data["data"]["phone_number"] == sample_contact_data["phone_number"]
        assert data["data"]["email"] == sample_contact_data["email"]
        assert data["data"]["address"] == sample_contact_data["address"]
        assert "id" in data["data"]
        assert "created_at" in data["data"]

    @pytest.mark.asyncio
    async def test_create_contact_minimal(self, client: AsyncClient):
        data = {
            "name": "Minimal User",
            "phone_number": "+14155552673",
        }
        response = await client.post("/api/v1/contacts", json=data)
        assert response.status_code == 201
        result = response.json()
        assert result["data"]["email"] is None
        assert result["data"]["address"] is None

    @pytest.mark.asyncio
    async def test_create_contact_duplicate_phone(
        self, client: AsyncClient, sample_contact_data
    ):
        await client.post("/api/v1/contacts", json=sample_contact_data)
        response = await client.post("/api/v1/contacts", json=sample_contact_data)
        assert response.status_code == 409
        assert "already exists" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_create_contact_duplicate_email(
        self, client: AsyncClient, sample_contact_data, sample_contact_data_2
    ):
        await client.post("/api/v1/contacts", json=sample_contact_data)
        duplicate_email_data = {
            **sample_contact_data_2,
            "email": sample_contact_data["email"],
        }
        response = await client.post("/api/v1/contacts", json=duplicate_email_data)
        assert response.status_code == 409
        assert "already exists" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_create_contact_invalid_phone(
        self, client: AsyncClient, invalid_phone_data
    ):
        response = await client.post("/api/v1/contacts", json=invalid_phone_data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_contact_invalid_email(
        self, client: AsyncClient, invalid_email_data
    ):
        response = await client.post("/api/v1/contacts", json=invalid_email_data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_contact_empty_name(self, client: AsyncClient):
        data = {
            "name": "   ",
            "phone_number": "+14155552674",
        }
        response = await client.post("/api/v1/contacts", json=data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_contact_missing_phone(self, client: AsyncClient):
        data = {"name": "No Phone"}
        response = await client.post("/api/v1/contacts", json=data)
        assert response.status_code == 422


class TestListContacts:
    @pytest.mark.asyncio
    async def test_list_contacts_empty(self, client: AsyncClient):
        response = await client.get("/api/v1/contacts")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"] == []
        assert data["total"] == 0
        assert data["page"] == 1

    @pytest.mark.asyncio
    async def test_list_contacts_with_data(self, client: AsyncClient, sample_contact_data):
        await client.post("/api/v1/contacts", json=sample_contact_data)
        response = await client.get("/api/v1/contacts")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 1
        assert data["total"] == 1
        assert data["data"][0]["name"] == sample_contact_data["name"]

    @pytest.mark.asyncio
    async def test_list_contacts_pagination(self, client: AsyncClient):
        for i in range(3):
            await client.post(
                "/api/v1/contacts",
                json={
                    "name": f"User {i}",
                    "phone_number": f"+141555527{i:02d}",
                },
            )

        response = await client.get("/api/v1/contacts?page=1&per_page=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2
        assert data["total"] == 3
        assert data["total_pages"] == 2

    @pytest.mark.asyncio
    async def test_list_contacts_search_by_name(
        self, client: AsyncClient, sample_contact_data, sample_contact_data_2
    ):
        await client.post("/api/v1/contacts", json=sample_contact_data)
        await client.post("/api/v1/contacts", json=sample_contact_data_2)
        response = await client.get("/api/v1/contacts?q=Test")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 1
        assert data["data"][0]["name"] == sample_contact_data["name"]
        assert data["total"] == 1

    @pytest.mark.asyncio
    async def test_list_contacts_search_by_phone(
        self, client: AsyncClient, sample_contact_data, sample_contact_data_2
    ):
        await client.post("/api/v1/contacts", json=sample_contact_data)
        await client.post("/api/v1/contacts", json=sample_contact_data_2)
        response = await client.get(
            f"/api/v1/contacts?q={sample_contact_data['phone_number']}"
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 1
        assert data["data"][0]["phone_number"] == sample_contact_data["phone_number"]
        assert data["total"] == 1

    @pytest.mark.asyncio
    async def test_list_contacts_search_no_results(
        self, client: AsyncClient, sample_contact_data
    ):
        await client.post("/api/v1/contacts", json=sample_contact_data)
        response = await client.get("/api/v1/contacts?q=nonexistent")
        assert response.status_code == 200
        data = response.json()
        assert data["data"] == []
        assert data["total"] == 0

    @pytest.mark.asyncio
    async def test_list_contacts_invalid_page(self, client: AsyncClient):
        response = await client.get("/api/v1/contacts?page=0")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_contacts_invalid_per_page(self, client: AsyncClient):
        response = await client.get("/api/v1/contacts?per_page=0")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_contacts_per_page_too_large(self, client: AsyncClient):
        response = await client.get("/api/v1/contacts?per_page=101")
        assert response.status_code == 422


class TestGetContact:
    @pytest.mark.asyncio
    async def test_get_contact_success(self, client: AsyncClient, sample_contact_data):
        create_response = await client.post("/api/v1/contacts", json=sample_contact_data)
        created_id = create_response.json()["data"]["id"]

        response = await client.get(f"/api/v1/contacts/{created_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Contact retrieved successfully"
        assert data["data"]["id"] == created_id
        assert data["data"]["name"] == sample_contact_data["name"]
        assert data["data"]["phone_number"] == sample_contact_data["phone_number"]

    @pytest.mark.asyncio
    async def test_get_contact_not_found(self, client: AsyncClient):
        response = await client.get("/api/v1/contacts/99999")
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_get_contact_invalid_id(self, client: AsyncClient):
        response = await client.get("/api/v1/contacts/abc")
        assert response.status_code == 422


class TestUpdateContact:
    @pytest.mark.asyncio
    async def test_update_contact_success(self, client: AsyncClient, sample_contact_data):
        create_response = await client.post("/api/v1/contacts", json=sample_contact_data)
        created_id = create_response.json()["data"]["id"]

        update_data = {
            "name": "Updated Name",
            "address": "Updated Address",
        }
        response = await client.put(f"/api/v1/contacts/{created_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Contact updated successfully"
        assert data["data"]["name"] == "Updated Name"
        assert data["data"]["address"] == "Updated Address"
        assert data["data"]["phone_number"] == sample_contact_data["phone_number"]
        assert data["data"]["email"] == sample_contact_data["email"]

    @pytest.mark.asyncio
    async def test_update_contact_phone_number(self, client: AsyncClient, sample_contact_data):
        create_response = await client.post("/api/v1/contacts", json=sample_contact_data)
        created_id = create_response.json()["data"]["id"]

        update_data = {"phone_number": "+14155552680"}
        response = await client.put(f"/api/v1/contacts/{created_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["phone_number"] == "+14155552680"

    @pytest.mark.asyncio
    async def test_update_contact_email(self, client: AsyncClient, sample_contact_data):
        create_response = await client.post("/api/v1/contacts", json=sample_contact_data)
        created_id = create_response.json()["data"]["id"]

        update_data = {"email": "updated@example.com"}
        response = await client.put(f"/api/v1/contacts/{created_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["email"] == "updated@example.com"

    @pytest.mark.asyncio
    async def test_update_contact_remove_email(self, client: AsyncClient, sample_contact_data):
        create_response = await client.post("/api/v1/contacts", json=sample_contact_data)
        created_id = create_response.json()["data"]["id"]

        update_data = {"email": None}
        response = await client.put(f"/api/v1/contacts/{created_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["email"] is None

    @pytest.mark.asyncio
    async def test_update_contact_not_found(self, client: AsyncClient):
        update_data = {"name": "Updated Name"}
        response = await client.put("/api/v1/contacts/99999", json=update_data)
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_contact_duplicate_phone(
        self, client: AsyncClient, sample_contact_data, sample_contact_data_2
    ):
        await client.post("/api/v1/contacts", json=sample_contact_data)
        create_response_2 = await client.post("/api/v1/contacts", json=sample_contact_data_2)
        created_id_2 = create_response_2.json()["data"]["id"]

        update_data = {"phone_number": sample_contact_data["phone_number"]}
        response = await client.put(f"/api/v1/contacts/{created_id_2}", json=update_data)
        assert response.status_code == 409
        assert "already exists" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_update_contact_duplicate_email(
        self, client: AsyncClient, sample_contact_data, sample_contact_data_2
    ):
        await client.post("/api/v1/contacts", json=sample_contact_data)
        create_response_2 = await client.post("/api/v1/contacts", json=sample_contact_data_2)
        created_id_2 = create_response_2.json()["data"]["id"]

        update_data = {"email": sample_contact_data["email"]}
        response = await client.put(f"/api/v1/contacts/{created_id_2}", json=update_data)
        assert response.status_code == 409
        assert "already exists" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_update_contact_invalid_phone(self, client: AsyncClient, sample_contact_data):
        create_response = await client.post("/api/v1/contacts", json=sample_contact_data)
        created_id = create_response.json()["data"]["id"]

        update_data = {"phone_number": "invalid-phone"}
        response = await client.put(f"/api/v1/contacts/{created_id}", json=update_data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_update_contact_invalid_email(self, client: AsyncClient, sample_contact_data):
        create_response = await client.post("/api/v1/contacts", json=sample_contact_data)
        created_id = create_response.json()["data"]["id"]

        update_data = {"email": "not-an-email"}
        response = await client.put(f"/api/v1/contacts/{created_id}", json=update_data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_update_contact_empty_name(self, client: AsyncClient, sample_contact_data):
        create_response = await client.post("/api/v1/contacts", json=sample_contact_data)
        created_id = create_response.json()["data"]["id"]

        update_data = {"name": "   "}
        response = await client.put(f"/api/v1/contacts/{created_id}", json=update_data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_update_contact_no_changes(self, client: AsyncClient, sample_contact_data):
        create_response = await client.post("/api/v1/contacts", json=sample_contact_data)
        created_id = create_response.json()["data"]["id"]

        update_data = {}
        response = await client.put(f"/api/v1/contacts/{created_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["name"] == sample_contact_data["name"]
        assert data["data"]["phone_number"] == sample_contact_data["phone_number"]


class TestDeleteContact:
    @pytest.mark.asyncio
    async def test_delete_contact_success(self, client: AsyncClient, sample_contact_data):
        create_response = await client.post("/api/v1/contacts", json=sample_contact_data)
        created_id = create_response.json()["data"]["id"]

        response = await client.delete(f"/api/v1/contacts/{created_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Contact deleted successfully"
        assert data["data"] is None

        get_response = await client.get(f"/api/v1/contacts/{created_id}")
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_contact_not_found(self, client: AsyncClient):
        response = await client.delete("/api/v1/contacts/99999")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_contact_invalid_id(self, client: AsyncClient):
        response = await client.delete("/api/v1/contacts/abc")
        assert response.status_code == 422


class TestRootAndHealth:
    @pytest.mark.asyncio
    async def test_root_endpoint(self, client: AsyncClient):
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "Phonebook API is running" in data["message"]
        assert "version" in data
        assert "documentation" in data

    @pytest.mark.asyncio
    async def test_health_check(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["database"] == "connected"
        assert "service" in data
        assert "version" in data


class TestEdgeCases:
    @pytest.mark.asyncio
    async def test_create_contact_long_name(self, client: AsyncClient):
        data = {
            "name": "A" * 255,
            "phone_number": "+14155552681",
        }
        response = await client.post("/api/v1/contacts", json=data)
        assert response.status_code == 201
        assert response.json()["data"]["name"] == "A" * 255

    @pytest.mark.asyncio
    async def test_create_contact_name_too_long(self, client: AsyncClient):
        data = {
            "name": "A" * 256,
            "phone_number": "+14155552682",
        }
        response = await client.post("/api/v1/contacts", json=data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_contact_long_address(self, client: AsyncClient):
        data = {
            "name": "Long Address",
            "phone_number": "+14155552683",
            "address": "B" * 1000,
        }
        response = await client.post("/api/v1/contacts", json=data)
        assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_create_contact_address_too_long(self, client: AsyncClient):
        data = {
            "name": "Too Long Address",
            "phone_number": "+14155552684",
            "address": "B" * 1001,
        }
        response = await client.post("/api/v1/contacts", json=data)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_contact_international_phone(self, client: AsyncClient):
        data = {
            "name": "International User",
            "phone_number": "+447911123456",
        }
        response = await client.post("/api/v1/contacts", json=data)
        assert response.status_code == 201
        assert response.json()["data"]["phone_number"] == "+447911123456"

    @pytest.mark.asyncio
    async def test_create_and_list_multiple_contacts(self, client: AsyncClient):
        for i in range(10):
            await client.post(
                "/api/v1/contacts",
                json={
                    "name": f"Bulk User {i}",
                    "phone_number": f"+141555528{i:02d}",
                },
            )

        response = await client.get("/api/v1/contacts")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 10
        assert len(data["data"]) == 10

    @pytest.mark.asyncio
    async def test_update_same_phone_same_contact(self, client: AsyncClient, sample_contact_data):
        create_response = await client.post("/api/v1/contacts", json=sample_contact_data)
        created_id = create_response.json()["data"]["id"]

        update_data = {"phone_number": sample_contact_data["phone_number"]}
        response = await client.put(f"/api/v1/contacts/{created_id}", json=update_data)
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_update_same_email_same_contact(self, client: AsyncClient, sample_contact_data):
        create_response = await client.post("/api/v1/contacts", json=sample_contact_data)
        created_id = create_response.json()["data"]["id"]

        update_data = {"email": sample_contact_data["email"]}
        response = await client.put(f"/api/v1/contacts/{created_id}", json=update_data)
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_search_case_insensitive(self, client: AsyncClient, sample_contact_data):
        await client.post("/api/v1/contacts", json=sample_contact_data)
        response = await client.get("/api/v1/contacts?q=test")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

        response = await client.get("/api/v1/contacts?q=TEST")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    @pytest.mark.asyncio
    async def test_pagination_second_page(self, client: AsyncClient):
        for i in range(5):
            await client.post(
                "/api/v1/contacts",
                json={
                    "name": f"Page User {i}",
                    "phone_number": f"+141555529{i:02d}",
                },
            )

        response = await client.get("/api/v1/contacts?page=2&per_page=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2
        assert data["page"] == 2
        assert data["total"] == 5

    @pytest.mark.asyncio
    async def test_pagination_last_page_partial(self, client: AsyncClient):
        for i in range(5):
            await client.post(
                "/api/v1/contacts",
                json={
                    "name": f"Partial User {i}",
                    "phone_number": f"+141555530{i:02d}",
                },
            )

        response = await client.get("/api/v1/contacts?page=3&per_page=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 1
        assert data["page"] == 3
        assert data["total_pages"] == 3
