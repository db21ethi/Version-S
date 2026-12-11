
import os

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from gps_service import validate_gps
from emergency_service import (
    save_location,
    save_sos
)


app = FastAPI(
    title="Guardian Vision AI",
    description="Emergency safety prototype API",
    version="1.0"
)


# API security key
def verify_api_key(x_api_key):

    required_key = os.getenv("GUARDIAN_API_KEY")

    if not required_key:
        raise HTTPException(
            status_code=503,
            detail="API security key is not configured."
        )

    if x_api_key != required_key:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key."
        )


# GPS request format
class LocationRequest(BaseModel):

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    accuracy: Optional[float] = None
    captured_at: Optional[str] = None


# SOS request format
class SOSRequest(BaseModel):

    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    message: str = "Emergency SOS activated"
    video_path: Optional[str] = None


@app.get("/")
def home():

    return {
        "project": "Guardian Vision AI",
        "status": "Backend running"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "police_connection": "Not configured"
    }


@app.post("/api/location")
def receive_location(
    data: LocationRequest,
    x_api_key: Optional[str] = Header(default=None)
):

    verify_api_key(x_api_key)

    valid, message = validate_gps(
        data.latitude,
        data.longitude,
        data.accuracy,
        data.captured_at
    )

    if not valid:
        raise HTTPException(
            status_code=400,
            detail=message
        )

    location_id = save_location(
        data.latitude,
        data.longitude,
        data.accuracy,
        data.captured_at,
        source="laptop_api"
    )

    return {
        "success": True,
        "location_id": location_id,
        "message": "GPS location saved"
    }


@app.post("/api/sos")
def receive_sos(
    data: SOSRequest,
    x_api_key: Optional[str] = Header(default=None)
):

    verify_api_key(x_api_key)

    if (
        (data.latitude is None) !=
        (data.longitude is None)
    ):
        raise HTTPException(
            status_code=400,
            detail="Provide both latitude and longitude."
        )

    sos_id = save_sos(
        latitude=data.latitude,
        longitude=data.longitude,
        message=data.message,
        video_path=data.video_path
    )

    return {
        "success": True,
        "sos_id": sos_id,
        "status": "PENDING_OFFICIAL_INTEGRATION",
        "police_alert_sent": False,
        "message": (
            "SOS stored successfully. "
            "No police/control-room connection is configured."
        )
    }
