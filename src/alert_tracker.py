from dataclasses import dataclass
from datetime import datetime, timezone
from typing import List, Optional

VALID_SEVERITIES = {"CRITICAL", "MAJOR", "MINOR"}
SLA_MINUTES = {
    "CRITICAL": 15,
    "MAJOR": 60,
    "MINOR": 240,
}


@dataclass
class Alert:
    alert_id: int
    site_code: str
    alert_type: str
    severity: str
    status: str = "OPEN"
    occurrences: int = 1
    sla_minutes: int = 240
    last_seen_at: str = ""
    resolution_note: Optional[str] = None


class AlertTracker:
    def __init__(self) -> None:
        self._alerts: List[Alert] = []
        self._next_id = 1

    def ingest_alert(self, site_code: str, alert_type: str, severity: str) -> Alert:
        normalized_site = (site_code or "").strip().upper()
        normalized_type = (alert_type or "").strip().upper()
        normalized_sev = (severity or "").strip().upper()

        if not normalized_site or not normalized_type or normalized_sev not in VALID_SEVERITIES:
            raise ValueError("Payload de alerta inválido")

        now = datetime.now(timezone.utc).isoformat()

        for alert in self._alerts:
            if (
                alert.status == "OPEN"
                and alert.site_code == normalized_site
                and alert.alert_type == normalized_type
            ):
                alert.occurrences += 1
                alert.last_seen_at = now
                return alert

        alert = Alert(
            alert_id=self._next_id,
            site_code=normalized_site,
            alert_type=normalized_type,
            severity=normalized_sev,
            sla_minutes=SLA_MINUTES[normalized_sev],
            last_seen_at=now,
        )
        self._next_id += 1
        self._alerts.append(alert)
        return alert

    def list_alerts(
        self, severity: Optional[str] = None, status: Optional[str] = None
    ) -> List[Alert]:
        rank = {"CRITICAL": 0, "MAJOR": 1, "MINOR": 2}
        items = self._alerts
        if severity:
            items = [a for a in items if a.severity == severity.upper()]
        if status:
            items = [a for a in items if a.status == status.upper()]
        return sorted(items, key=lambda a: (rank.get(a.severity, 9), a.alert_id))

    def resolve_alert(self, alert_id: int, resolution_note: str) -> Alert:
        note = (resolution_note or "").strip()
        if not note:
            raise ValueError("La nota de resolución es obligatoria")

        for alert in self._alerts:
            if alert.alert_id == alert_id:
                if alert.status != "OPEN":
                    raise RuntimeError("La alerta ya está cerrada")
                alert.status = "RESOLVED"
                alert.resolution_note = note
                return alert

        raise KeyError("Alerta no encontrada")

    def test_deduplication_ignores_spaces_and_case():
        tracker = AlertTracker()
        first = tracker.ingest_alert(" lim-site-02 ", "SITE_DOWN", "CRITICAL")
        second = tracker.ingest_alert("LIM-SITE-02", "SITE_DOWN", "CRITICAL")

        assert first.alert_id == second.alert_id
        assert second.occurrences == 2
        assert second.site_code == "LIM-SITE-02"



