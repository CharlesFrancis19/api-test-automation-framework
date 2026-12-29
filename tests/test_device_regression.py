"""Regression tests: error handling, validation and state transitions.

These guard behaviour that has historically broken in similar APIs —
silent acceptance of bad input, wrong error codes, and state changes
that do not persist.
"""
import pytest

from data.test_data import VALID_DEVICE
from framework.assertions import assert_error_response, assert_status

pytestmark = pytest.mark.regression


def test_get_unknown_device_returns_404_with_error(api):
    assert_error_response(api.get("/devices/9999"), 404)


def test_update_unknown_device_returns_404(api):
    assert_error_response(api.put("/devices/9999", json={"zone": "X"}), 404)


def test_delete_unknown_device_returns_404(api):
    assert_error_response(api.delete("/devices/9999"), 404)


def test_readings_for_unknown_device_returns_404(api):
    assert_error_response(api.get("/devices/9999/readings"), 404)


def test_unknown_route_returns_404(api):
    assert_error_response(api.get("/no-such-route"), 404)


def test_create_with_invalid_json_body_returns_400(api):
    resp = api.post("/devices", json=None)
    # requests sends "null" -> body parses as None -> must be a clean 400
    assert_error_response(resp, 400)


def test_update_with_invalid_status_is_rejected(api):
    assert_error_response(api.put("/devices/1", json={"status": "online"}), 400)
    # and the stored value must be unchanged
    assert api.get("/devices/1").json["status"] == "disarmed"


def test_update_with_malformed_firmware_is_rejected(api):
    assert_error_response(api.put("/devices/1", json={"firmware": "2.0"}), 400)


def test_arm_then_disarm_state_transitions_persist(api):
    assert_status(api.post("/devices/2/arm"), 200)
    assert api.get("/devices/2").json["status"] == "armed"
    assert_status(api.post("/devices/2/disarm"), 200)
    assert api.get("/devices/2").json["status"] == "disarmed"


def test_arm_unknown_device_returns_404(api):
    assert_error_response(api.post("/devices/9999/arm"), 404)


def test_create_does_not_reuse_deleted_ids(api):
    created = api.post("/devices", json=VALID_DEVICE)
    first_id = created.json["id"]
    api.delete(f"/devices/{first_id}")
    created_again = api.post("/devices", json=VALID_DEVICE)
    assert created_again.json["id"] != first_id, (
        "DEFECT: id of a deleted device was reused"
    )
