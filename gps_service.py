
from datetime import datetime, timezone


def validate_gps(latitude, longitude, accuracy=None, captured_at=None):
    """
    Validate GPS coordinates before saving an emergency location.
    """

    if latitude is None or longitude is None:
        return False, "GPS location is unavailable."

    try:
        latitude = float(latitude)
        longitude = float(longitude)
    except (ValueError, TypeError):
        return False, "Invalid GPS coordinates."

    if not -90 <= latitude <= 90:
        return False, "Invalid latitude."

    if not -180 <= longitude <= 180:
        return False, "Invalid longitude."

    if accuracy is not None:
        try:
            accuracy = float(accuracy)
        except (ValueError, TypeError):
            return False, "Invalid GPS accuracy."

        if accuracy < 0:
            return False, "Invalid GPS accuracy."

        if accuracy > 100:
            return False, "GPS accuracy is too low."

    if captured_at:
        try:
            timestamp = datetime.fromisoformat(
                captured_at.replace("Z", "+00:00")
            )

            if timestamp.tzinfo is None:
                return False, "GPS timestamp must include timezone."

            age = (
                datetime.now(timezone.utc) - timestamp.astimezone(timezone.utc)
            ).total_seconds()

            if age < -30 or age > 180:
                return False, "GPS location is outdated."

        except (ValueError, TypeError):
            return False, "Invalid GPS timestamp."

    return True, "GPS location validated successfully."
