
import json
from pathlib import Path
from datetime import datetime, timezone

ALERT_DIR = Path(__file__).resolve().parent / "pending_alerts"
ALERT_DIR.mkdir(exist_ok=True)


def prepare_police_alert(
    incident_id,
    video_path,
    latitude=None,
    longitude=None
):
    alert = {
        "incident_id": incident_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "video_path": str(video_path),
        "latitude": latitude,
        "longitude": longitude,
        "alert_status": "PENDING_OFFICIAL_INTEGRATION",
        "police_alert_sent": False,
        "message": (
            "Emergency alert prepared. "
            "No official police connection is configured."
        )
    }

    filename = f"alert_{incident_id}.json"
    alert_path = ALERT_DIR / filename

    with open(alert_path, "w", encoding="utf-8") as file:
        json.dump(alert, file, indent=4)

    return str(alert_path), alert
