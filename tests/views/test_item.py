"""Item CRUD 엔드포인트 통합 테스트.

테스트용 SQLite DB를 사용하여 /api/v1/items 엔드포인트의
전체 요청/응답 흐름을 검증합니다.
"""

import pytest
from httpx import AsyncClient


# --- Create ---


@pytest.mark.asyncio
async def test_create_item(client: AsyncClient):
    """POST /api/v1/items — 정상 생성."""
    response = await client.post("/api/v1/items", json={"name": "test-item", "description": "hello"})
    assert response.status_code == 201
    body = response.json()
    assert body["data"]["name"] == "test-item"
    assert body["data"]["description"] == "hello"
    assert body["data"]["id"] is not None
    assert body["message"] == "ok"


@pytest.mark.asyncio
async def test_create_item_without_description(client: AsyncClient):
    """POST /api/v1/items — description 없이 생성."""
    response = await client.post("/api/v1/items", json={"name": "minimal"})
    assert response.status_code == 201
    assert response.json()["data"]["description"] is None


@pytest.mark.asyncio
async def test_create_item_empty_name_rejected(client: AsyncClient):
    """POST /api/v1/items — 빈 name 거부 (422)."""
    response = await client.post("/api/v1/items", json={"name": ""})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_item_name_too_long_rejected(client: AsyncClient):
    """POST /api/v1/items — name 255자 초과 거부 (422)."""
    response = await client.post("/api/v1/items", json={"name": "x" * 256})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_item_missing_name_rejected(client: AsyncClient):
    """POST /api/v1/items — name 누락 거부 (422)."""
    response = await client.post("/api/v1/items", json={})
    assert response.status_code == 422


# --- Get ---


@pytest.mark.asyncio
async def test_get_item(client: AsyncClient):
    """GET /api/v1/items/{id} — 정상 조회."""
    create_resp = await client.post("/api/v1/items", json={"name": "find-me"})
    item_id = create_resp.json()["data"]["id"]

    response = await client.get(f"/api/v1/items/{item_id}")
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["id"] == item_id
    assert body["data"]["name"] == "find-me"


@pytest.mark.asyncio
async def test_get_item_not_found(client: AsyncClient):
    """GET /api/v1/items/{id} — 존재하지 않는 ID (404)."""
    response = await client.get("/api/v1/items/9999")
    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


# --- List ---


@pytest.mark.asyncio
async def test_list_items(client: AsyncClient):
    """GET /api/v1/items — 페이지네이션 응답 형식 확인."""
    for i in range(3):
        await client.post("/api/v1/items", json={"name": f"item-{i}"})

    response = await client.get("/api/v1/items", params={"page": 1, "size": 2})
    assert response.status_code == 200
    body = response.json()
    assert len(body["data"]) == 2
    assert body["total"] == 3
    assert body["page"] == 1
    assert body["size"] == 2


@pytest.mark.asyncio
async def test_list_items_empty(client: AsyncClient):
    """GET /api/v1/items — 데이터 없을 때 빈 리스트."""
    response = await client.get("/api/v1/items")
    assert response.status_code == 200
    body = response.json()
    assert body["data"] == []
    assert body["total"] == 0


@pytest.mark.asyncio
async def test_list_items_invalid_page_rejected(client: AsyncClient):
    """GET /api/v1/items — page=0 거부 (422)."""
    response = await client.get("/api/v1/items", params={"page": 0})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_items_size_over_limit_rejected(client: AsyncClient):
    """GET /api/v1/items — size=200 거부 (422)."""
    response = await client.get("/api/v1/items", params={"size": 200})
    assert response.status_code == 422


# --- Update ---


@pytest.mark.asyncio
async def test_update_item(client: AsyncClient):
    """PATCH /api/v1/items/{id} — 전체 필드 수정."""
    create_resp = await client.post("/api/v1/items", json={"name": "old", "description": "old-desc"})
    item_id = create_resp.json()["data"]["id"]

    response = await client.patch(f"/api/v1/items/{item_id}", json={"name": "new", "description": "new-desc"})
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["name"] == "new"
    assert body["data"]["description"] == "new-desc"


@pytest.mark.asyncio
async def test_update_item_partial(client: AsyncClient):
    """PATCH /api/v1/items/{id} — 일부 필드만 수정."""
    create_resp = await client.post("/api/v1/items", json={"name": "keep", "description": "change"})
    item_id = create_resp.json()["data"]["id"]

    response = await client.patch(f"/api/v1/items/{item_id}", json={"description": "changed"})
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["name"] == "keep"
    assert body["data"]["description"] == "changed"


@pytest.mark.asyncio
async def test_update_item_not_found(client: AsyncClient):
    """PATCH /api/v1/items/{id} — 존재하지 않는 ID (404)."""
    response = await client.patch("/api/v1/items/9999", json={"name": "nope"})
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_item_name_too_long_rejected(client: AsyncClient):
    """PATCH /api/v1/items/{id} — name 255자 초과 거부 (422)."""
    create_resp = await client.post("/api/v1/items", json={"name": "valid"})
    item_id = create_resp.json()["data"]["id"]

    response = await client.patch(f"/api/v1/items/{item_id}", json={"name": "x" * 256})
    assert response.status_code == 422


# --- Delete ---


@pytest.mark.asyncio
async def test_delete_item(client: AsyncClient):
    """DELETE /api/v1/items/{id} — 정상 삭제 후 조회 시 404."""
    create_resp = await client.post("/api/v1/items", json={"name": "delete-me"})
    item_id = create_resp.json()["data"]["id"]

    response = await client.delete(f"/api/v1/items/{item_id}")
    assert response.status_code == 204

    get_resp = await client.get(f"/api/v1/items/{item_id}")
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_item_not_found(client: AsyncClient):
    """DELETE /api/v1/items/{id} — 존재하지 않는 ID (404)."""
    response = await client.delete("/api/v1/items/9999")
    assert response.status_code == 404
