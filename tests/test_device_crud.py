"""Functional CRUD tests, including data-driven create/update cases."""
import pytest

from data.test_data import CREATE_CASES, UPDATE_CASES, VALID_DEVICE
from framework.assertions import (
    assert_device_schema,
    assert_field,
    assert_status,
)

pytestmark = pytest.mark.functional


@pytest.mark.parametrize("payload,expected,description", CREATE_CASES,
                         ids=[c[2] for c in CREATE_CASES])
def test_create_device_data_driven(api, payload, expected, description):
    resp = api.post("/devices", json=payload)
    assert_status(resp, expected)
    if expected == 201:
        assert_device_schema(resp.json, context="created device")
        assert_field(resp.json, "name", payload["name"], "created device")


def test_created_device_can_be_retrieved(api):
    created = api.post("/devices", json=VALID_DEVICE)
    assert_status(created, 201)
    fetched = api.get(f"/devices/{created.json['id']}")
    assert_status(fetched, 200)
    assert fetched.json == created.json


@pytest.mark.parametrize("payload,field,expected", UPDATE_CASES)
def test_update_device_fields(api, payload, field, expected):
    resp = api.put("/devices/1", json=payload)
    assert_status(resp, 200)
    assert_field(resp.json, field, expected, "updated device")


def test_delete_device_removes_it(api):
    created = api.post("/devices", json=VALID_DEVICE)
    device_id = created.json["id"]
    assert_status(api.delete(f"/devices/{device_id}"), 204)
    assert_status(api.get(f"/devices/{device_id}"), 404)
