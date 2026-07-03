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
        assert data["items"] == []
        assert data["total"] == 0
        assert data["page"] == 1

    @pytest.mark.asyncio
    async def test_list_contacts_with_data(self, client: AsyncClient, sample_contact_data):
        await client.post("/api/v1/contacts", json=sample_contact_data)
        response = await client.get("/api/v1/contacts")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1
        assert data["total"] == 1
        assert data["items"][0]["name"] == sample_contact_data["name"]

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

        response = await client.get("/api/v1/contacts?page=1&limit=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
        assert data["total"] == 3
        assert data["total_pages"] == 2

    @pytest.mark.asyncio
    async def test_list_contacts_search_by_name(
        self, client: AsyncClient, sample_contact_data, sample_contact_data_2
    ):
        await client.post("/api/v1/contacts", json=sample_contact_data)
        await client.post("/api/v1/contacts", json=sample_contact_data_2)
        response = await client.get("/api/v1/contacts?search=Test")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["name"] == sample_contact_data["name"]
        assert data["total"] == 1

    @pytest.mark.asyncio
    async def test_list_contacts_search_by_phone(
        self, client: AsyncClient, sample_contact_data, sample_contact_data_2
    ):
        await client.post("/api/v1/contacts", json=sample_contact_data)
        await client.post("/api/v1/contacts", json=sample_contact_data_2)
        response = await client.get(
            f"/api/v1/contacts?search={sample_contact_data['phone_number']}"
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["phone_number"] == sample_contact_data["phone_number"]
        assert data["total"] == 1

    @pytest.mark.asyncio
    async def test_list_contacts_search_no_results(
        self, client: AsyncClient, sample_contact_data
    ):
        await client.post("/api/v1/contacts", json=sample_contact_data)
        response = await client.get("/api/v1/contacts?search=nonexistent")
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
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

    # ---- new param validation ----

    @pytest.mark.asyncio
    async def test_list_contacts_invalid_limit(self, client: AsyncClient):
        response = await client.get("/api/v1/contacts?limit=0")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_contacts_limit_too_large(self, client: AsyncClient):
        response = await client.get("/api/v1/contacts?limit=101")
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
        assert len(data["items"]) == 10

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
        response = await client.get("/api/v1/contacts?search=test")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

        response = await client.get("/api/v1/contacts?search=TEST")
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

        response = await client.get("/api/v1/contacts?page=2&limit=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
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

        response = await client.get("/api/v1/contacts?page=3&limit=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1
        assert data["page"] == 3
        assert data["total_pages"] == 3


class TestPaginationParams:
    """Tests for new search/limit query parameters and combined search+pagination."""

    @pytest.mark.asyncio
    async def test_new_search_param(self, client: AsyncClient, sample_contact_data, sample_contact_data_2):
        """'search' param filters contacts by name or phone."""
        await client.post("/api/v1/contacts", json=sample_contact_data)
        await client.post("/api/v1/contacts", json=sample_contact_data_2)

        response = await client.get("/api/v1/contacts?search=Test")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == sample_contact_data["name"]

    @pytest.mark.asyncio
    async def test_new_limit_param(self, client: AsyncClient):
        """'limit' param controls page size."""
        for i in range(5):
            await client.post(
                "/api/v1/contacts",
                json={"name": f"Limit User {i}", "phone_number": f"+141555531{i:02d}"},
            )

        response = await client.get("/api/v1/contacts?limit=3")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 3
        assert data["limit"] == 3
        assert data["total"] == 5
        assert data["total_pages"] == 2

    @pytest.mark.asyncio
    async def test_search_and_limit_combined(self, client: AsyncClient):
        """search + limit + page all work together correctly."""
        for i in range(6):
            await client.post(
                "/api/v1/contacts",
                json={"name": f"Alpha User {i}", "phone_number": f"+141555532{i:02d}"},
            )
        # Create contacts that should NOT appear in search results
        for i in range(3):
            await client.post(
                "/api/v1/contacts",
                json={"name": f"Beta User {i}", "phone_number": f"+141555533{i:02d}"},
            )

        # First page: 2 results out of 6 matching "Alpha"
        response = await client.get("/api/v1/contacts?search=Alpha&limit=2&page=1")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 6
        assert data["total_pages"] == 3
        assert len(data["items"]) == 2
        assert data["page"] == 1
        assert data["limit"] == 2
        # All returned items should match the search term
        for item in data["items"]:
            assert "Alpha" in item["name"]

    @pytest.mark.asyncio
    async def test_response_shape_has_required_fields(self, client: AsyncClient):
        """Ensure the response always contains items, page, limit, total, total_pages."""
        response = await client.get("/api/v1/contacts")
        assert response.status_code == 200
        data = response.json()
        for field in ("items", "page", "limit", "total", "total_pages"):
            assert field in data, f"Missing field: {field}"

    @pytest.mark.asyncio
    async def test_legacy_q_param_still_works(self, client: AsyncClient, sample_contact_data, sample_contact_data_2):
        """Legacy 'q' query param must still filter results (backwards compat)."""
        await client.post("/api/v1/contacts", json=sample_contact_data)
        await client.post("/api/v1/contacts", json=sample_contact_data_2)

        response = await client.get("/api/v1/contacts?q=Test")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == sample_contact_data["name"]

    @pytest.mark.asyncio
    async def test_legacy_per_page_param_still_works(self, client: AsyncClient):
        """Legacy 'per_page' query param must still control page size (backwards compat)."""
        for i in range(5):
            await client.post(
                "/api/v1/contacts",
                json={"name": f"Compat User {i}", "phone_number": f"+141555534{i:02d}"},
            )

        response = await client.get("/api/v1/contacts?per_page=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
        assert data["total"] == 5

    @pytest.mark.asyncio
    async def test_search_takes_priority_over_q(self, client: AsyncClient, sample_contact_data, sample_contact_data_2):
        """When both 'search' and 'q' are provided, 'search' takes priority."""
        await client.post("/api/v1/contacts", json=sample_contact_data)
        await client.post("/api/v1/contacts", json=sample_contact_data_2)

        # 'search=Jane' should win over 'q=Test'
        response = await client.get("/api/v1/contacts?search=Jane&q=Test")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == sample_contact_data_2["name"]

    @pytest.mark.asyncio
    async def test_limit_takes_priority_over_per_page(self, client: AsyncClient):
        """When both 'limit' and 'per_page' are provided, 'limit' takes priority."""
        for i in range(5):
            await client.post(
                "/api/v1/contacts",
                json={"name": f"Priority User {i}", "phone_number": f"+141555535{i:02d}"},
            )

        # limit=1 should win over per_page=5
        response = await client.get("/api/v1/contacts?limit=1&per_page=5")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1
        assert data["limit"] == 1
        assert data["total_pages"] == 5

    @pytest.mark.asyncio
    async def test_empty_search_returns_all(self, client: AsyncClient, sample_contact_data):
        """An empty search string should return all contacts (not filter)."""
        await client.post("/api/v1/contacts", json=sample_contact_data)
        response = await client.get("/api/v1/contacts?search=")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1


class TestSuggestions:
    """Tests for GET /api/v1/contacts/suggestions."""

    BASE = "/api/v1/contacts/suggestions"

    # ── Helpers ──────────────────────────────────────────────────────────────

    async def _create(self, client, name: str, phone: str) -> None:
        resp = await client.post("/api/v1/contacts", json={"name": name, "phone_number": phone})
        assert resp.status_code == 201

    # ── Tests ─────────────────────────────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_suggestions_response_shape(self, client: AsyncClient):
        """Response always contains 'suggestions' (list) and 'count' (int)."""
        response = await client.get(f"{self.BASE}?q=anything")
        assert response.status_code == 200
        data = response.json()
        assert "suggestions" in data
        assert "count" in data
        assert isinstance(data["suggestions"], list)
        assert isinstance(data["count"], int)

    @pytest.mark.asyncio
    async def test_suggestions_basic_match(self, client: AsyncClient):
        """Returns names that contain the query substring."""
        await self._create(client, "Alice Wonderland", "+14155550001")
        await self._create(client, "Alice Cooper", "+14155550002")
        await self._create(client, "Bob Marley", "+14155550003")

        response = await client.get(f"{self.BASE}?q=Alice")
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 2
        assert set(data["suggestions"]) == {"Alice Wonderland", "Alice Cooper"}

    @pytest.mark.asyncio
    async def test_suggestions_case_insensitive(self, client: AsyncClient):
        """Matching is case-insensitive."""
        await self._create(client, "Charlie Brown", "+14155550004")

        for query in ("charlie", "CHARLIE", "ChArLiE"):
            response = await client.get(f"{self.BASE}?q={query}")
            assert response.status_code == 200
            data = response.json()
            assert "Charlie Brown" in data["suggestions"], f"Failed for query={query!r}"

    @pytest.mark.asyncio
    async def test_suggestions_max_10(self, client: AsyncClient):
        """Never returns more than 10 suggestions."""
        for i in range(15):
            await self._create(client, f"David Clone {i}", f"+1415555{i:04d}")

        response = await client.get(f"{self.BASE}?q=David")
        assert response.status_code == 200
        data = response.json()
        assert len(data["suggestions"]) <= 10
        assert data["count"] <= 10

    @pytest.mark.asyncio
    async def test_suggestions_no_duplicates(self, client: AsyncClient):
        """Duplicate names are deduplicated — each unique name appears once."""
        # Two contacts share the exact same name (different phones)
        await self._create(client, "Duplicate Name", "+14155550010")
        await self._create(client, "Duplicate Name", "+14155550011")

        response = await client.get(f"{self.BASE}?q=Duplicate")
        assert response.status_code == 200
        data = response.json()
        assert data["suggestions"].count("Duplicate Name") == 1
        assert data["count"] == 1

    @pytest.mark.asyncio
    async def test_suggestions_empty_query_returns_empty(self, client: AsyncClient):
        """An empty q= returns an empty suggestions list (not an error)."""
        await self._create(client, "Eve Smith", "+14155550012")

        response = await client.get(f"{self.BASE}?q=")
        assert response.status_code == 200
        data = response.json()
        assert data["suggestions"] == []
        assert data["count"] == 0

    @pytest.mark.asyncio
    async def test_suggestions_whitespace_query_returns_empty(self, client: AsyncClient):
        """A whitespace-only query is treated as blank and returns no suggestions."""
        await self._create(client, "Frank Castle", "+14155550013")

        response = await client.get(f"{self.BASE}?q=   ")
        assert response.status_code == 200
        data = response.json()
        assert data["suggestions"] == []
        assert data["count"] == 0

    @pytest.mark.asyncio
    async def test_suggestions_no_match(self, client: AsyncClient):
        """Returns empty list when no name matches."""
        await self._create(client, "Grace Hopper", "+14155550014")

        response = await client.get(f"{self.BASE}?q=zzznomatch")
        assert response.status_code == 200
        data = response.json()
        assert data["suggestions"] == []
        assert data["count"] == 0

    @pytest.mark.asyncio
    async def test_suggestions_partial_match(self, client: AsyncClient):
        """Matches on any substring within the name, not just prefix."""
        await self._create(client, "Hank Pym", "+14155550015")

        response = await client.get(f"{self.BASE}?q=Py")  # matches middle of "Pym"
        assert response.status_code == 200
        data = response.json()
        assert "Hank Pym" in data["suggestions"]

    @pytest.mark.asyncio
    async def test_suggestions_sorted_alphabetically(self, client: AsyncClient):
        """Suggestions are returned in ascending alphabetical order."""
        await self._create(client, "Zebra Man", "+14155550016")
        await self._create(client, "Alpha Man", "+14155550017")
        await self._create(client, "Mango Man", "+14155550018")

        response = await client.get(f"{self.BASE}?q=Man")
        assert response.status_code == 200
        names = response.json()["suggestions"]
        assert names == sorted(names)

    @pytest.mark.asyncio
    async def test_suggestions_does_not_conflict_with_contact_by_id(self, client: AsyncClient):
        """Ensure the /suggestions path is not captured by /{contact_id}."""
        # If routing were wrong, this would return a 422 (invalid int) or 404
        response = await client.get(f"{self.BASE}?q=test")
        assert response.status_code == 200  # must be a valid suggestions response
        assert "suggestions" in response.json()

