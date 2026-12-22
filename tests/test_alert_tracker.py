import pytest
from src.alert_tracker import AlertTracker


def test_ingest_and_deduplicate_open_alert():
    tracker = AlertTracker()
    first = tracker.ingest_alert(" lim-site-01 ", "SITE_DOWN", "CRITICAL")
    second = tracker.ingest_alert("LIM-SITE-01", "SITE_DOWN", "CRITICAL")

    assert first.alert_id == second.alert_id
    assert first.site_code == "LIM-SITE-01"
    assert first.sla_minutes == 15
    assert second.occurrences == 2


def test_resolve_alert_requires_note_and_blocks_double_close():
    tracker = AlertTracker()
    alert = tracker.ingest_alert("AQP-04", "HIGH_LATENCY", "MAJOR")

    with pytest.raises(ValueError):
        tracker.resolve_alert(alert.alert_id, "   ")

    resolved = tracker.resolve_alert(alert.alert_id, "Enlace restablecido en router")
    assert resolved.status == "RESOLVED"

    with pytest.raises(RuntimeError):
        tracker.resolve_alert(alert.alert_id, "Duplicado")


def test_invalid_payload_raises():
    tracker = AlertTracker()
    with pytest.raises(ValueError):
        tracker.ingest_alert("", "SITE_DOWN", "INVALID")

def test_deduplication_ignores_spaces_and_case():
    tracker = AlertTracker()
    first = tracker.ingest_alert(" lim-site-02 ", "SITE_DOWN", "CRITICAL")
    second = tracker.ingest_alert("LIM-SITE-02", "SITE_DOWN", "CRITICAL")

    assert first.alert_id == second.alert_id
    assert second.occurrences == 2
    assert second.site_code == "LIM-SITE-02"


def test_nat4_resolution_note_stored_and_trimmed():
    tracker = AlertTracker()
    alert = tracker.ingest_alert("LIM-SITE-05", "SITE_DOWN", "CRITICAL")

    resolved = tracker.resolve_alert(alert.alert_id, "  Enlace restablecido  ")
    assert resolved.status == "RESOLVED"
    assert resolved.resolution_note == "Enlace restablecido"
    assert False, "forzar fallo NAT-4"
