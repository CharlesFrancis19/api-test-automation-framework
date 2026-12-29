"""Smoke + functional tests: service health and device listing."""
import pytest

from framework.assertions import assert_device_schema, assert_status

pytestmark = pytest.mark.functional


@pytest.mark.smoke
def test_health_endpoint_reports_ok(api):
    resp = api.get("/health")
    assert_status(resp, 200)
    assert resp.json["status"] == "ok"


@pytest.mark.smoke
def test_list_devices_returns_seed_devices(api):
    resp = api.get("/devices")
    assert_status(resp, 200)
    devices = resp.json["devices"]
    assert len(devices) == 3, f"expected 3 seed devices, got {len(devices)}"
    for device in devices:
        assert_device_schema(device)


def test_list_devices_are_sorted_by_id(api):
    resp = api.get("/devices")
    ids = [d["id"] for d in resp.json["devices"]]
    assert ids == sorted(ids), f"devices not sorted by id: {ids}"


def test_get_single_device_by_id(api):
    resp = api.get("/devices/2")
    assert_status(resp, 200)
    assert resp.json["name"] == "PIR Motion Sensor"
    assert_device_schema(resp.json)


def test_get_device_readings(api):
    resp = api.get("/devices/1/readings")
    assert_status(resp, 200)
    for key in ("device_id", "battery_percent", "signal_strength_dbm",
                "temperature_c", "status"):
        assert key in resp.json, f"readings missing '{key}': {resp.json}"
    assert 0 <= resp.json["battery_percent"] <= 100
