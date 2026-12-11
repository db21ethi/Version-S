
import streamlit as st
import pandas as pd

from streamlit_geolocation import streamlit_geolocation

from gps_service import validate_gps

from webcam_service import (
    record_webcam_video,
    test_webcam
)

from emergency_service import (
    initialize_database,
    get_locations,
    get_sos_history,
    get_incidents,
    save_location,
    save_sos,
    save_webcam_incident
)

from police_alert_service import prepare_police_alert


# ---------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------

st.set_page_config(
    page_title="Guardian Vision AI",
    page_icon="🛡️",
    layout="wide"
)

initialize_database()


# ---------------------------------------
# SESSION STATE
# ---------------------------------------

if "latest_video" not in st.session_state:
    st.session_state.latest_video = None

if "gps_latitude" not in st.session_state:
    st.session_state.gps_latitude = None

if "gps_longitude" not in st.session_state:
    st.session_state.gps_longitude = None

if "gps_accuracy" not in st.session_state:
    st.session_state.gps_accuracy = None

if "last_saved_location" not in st.session_state:
    st.session_state.last_saved_location = None


# ---------------------------------------
# HEADER
# ---------------------------------------

st.title("🛡️ Guardian Vision AI")

st.subheader(
    "AI-Powered Emergency Safety System"
)

st.info(
    "Laptop-based system | Live browser location | "
    "YOLO AI | Webcam monitoring | Emergency SOS"
)

st.warning(
    "Emergency response integration is not yet configured. "
    "This application does not currently send alerts to police. "
    "For a real emergency in India, call 112."
)


# ---------------------------------------
# DASHBOARD METRICS
# ---------------------------------------

locations = get_locations()
sos_history = get_sos_history()
incidents = get_incidents()

c1, c2, c3 = st.columns(3)

c1.metric(
    "GPS Records",
    len(locations)
)

c2.metric(
    "SOS Alerts",
    len(sos_history)
)

c3.metric(
    "Total Incidents",
    len(incidents)
)


# ---------------------------------------
# AUTOMATIC BROWSER GPS LOCATION
# ---------------------------------------

st.divider()

st.header("📍 Automatic GPS Location")

st.write(
    "Allow your browser to access your location. "
    "Guardian Vision AI will retrieve the available coordinates."
)

location = streamlit_geolocation()

if (
    isinstance(location, dict)
    and location.get("latitude") is not None
    and location.get("longitude") is not None
):

    latitude = float(location["latitude"])
    longitude = float(location["longitude"])
    accuracy = location.get("accuracy")

    valid, message = validate_gps(
        latitude,
        longitude,
        accuracy
    )

    if valid:

        st.session_state.gps_latitude = latitude
        st.session_state.gps_longitude = longitude
        st.session_state.gps_accuracy = accuracy

        location_key = (
            latitude,
            longitude,
            accuracy
        )

        if location_key != st.session_state.last_saved_location:

            save_location(
                latitude,
                longitude,
                accuracy,
                source="browser_geolocation"
            )

            st.session_state.last_saved_location = location_key

        st.success("Location received successfully.")

        col1, col2 = st.columns(2)

        col1.metric(
            "Latitude",
            f"{latitude:.6f}"
        )

        col2.metric(
            "Longitude",
            f"{longitude:.6f}"
        )

        if accuracy is not None:
            st.write(
                f"Reported location accuracy: {accuracy} metres"
            )

        st.map(
            pd.DataFrame({
                "lat": [latitude],
                "lon": [longitude]
            })
        )

    else:

        st.error(message)

else:

    st.info(
        "Location is not available yet. "
        "Use the location button above and allow browser permission."
    )

    if st.session_state.gps_latitude is not None:

        st.caption(
            "Previously received location is retained for this session. "
            "It may not represent your current location."
        )


# ---------------------------------------
# WEBCAM TEST
# ---------------------------------------

st.divider()

st.header("📷 Laptop Webcam")

st.write(
    "Check whether your laptop camera is accessible."
)

if st.button("Test Laptop Webcam"):

    working, message = test_webcam()

    if working:
        st.success(message)

    else:
        st.error(message)


# ---------------------------------------
# YOLO PERSON DETECTION
# ---------------------------------------

st.divider()

st.header("🤖 YOLO AI Person Detection")

st.write(
    "YOLO detects people in webcam frames during "
    "the emergency recording process."
)

st.caption(
    "This version runs detection during recording. "
    "Continuous background monitoring is not yet implemented."
)


# ---------------------------------------
# EMERGENCY VIDEO RECORDING
# ---------------------------------------

st.divider()

st.header("🚨 Emergency Video Recording")

st.write(
    "Use this button to simulate an emergency recording "
    "and create an incident record."
)

record_duration = st.slider(
    "Recording duration (seconds)",
    min_value=5,
    max_value=60,
    value=15
)

if st.button(
    "🔴 START EMERGENCY RECORDING",
    type="primary"
):

    preview = st.empty()
    progress = st.progress(0)

    with st.spinner(
        "Recording webcam video and running YOLO detection..."
    ):

        video_path, message = record_webcam_video(
            duration=record_duration,
            preview=preview,
            progress=progress
        )

    if video_path:

        incident_id = save_webcam_incident(
            video_path,
            latitude=st.session_state.gps_latitude,
            longitude=st.session_state.gps_longitude
        )

        alert_path, alert_data = prepare_police_alert(
            incident_id=incident_id,
            video_path=video_path,
            latitude=st.session_state.gps_latitude,
            longitude=st.session_state.gps_longitude
        )

        sos_id = save_sos(
            latitude=st.session_state.gps_latitude,
            longitude=st.session_state.gps_longitude,
            message="Laptop webcam emergency test",
            video_path=video_path
        )

        st.session_state.latest_video = video_path

        st.success(message)

        st.success(
            f"Incident #{incident_id} saved successfully."
        )

        st.success(
            f"SOS record #{sos_id} created."
        )

        st.warning(
            "Alert prepared locally but NOT sent to police. "
            "Official emergency-service integration is pending."
        )

        st.write(
            "Local alert record:",
            alert_path
        )

    else:

        st.error(message)


# ---------------------------------------
# LATEST VIDEO
# ---------------------------------------

if st.session_state.latest_video:

    st.divider()

    st.subheader("🎥 Latest Emergency Recording")

    st.video(
        st.session_state.latest_video
    )

    with open(
        st.session_state.latest_video,
        "rb"
    ) as video_file:

        st.download_button(
            label="⬇️ Download Emergency Video",
            data=video_file.read(),
            file_name="Guardian_Emergency_Recording.avi",
            mime="video/x-msvideo"
        )


# ---------------------------------------
# INCIDENT HISTORY
# ---------------------------------------

st.divider()

st.header("📋 Incident History")

incidents = get_incidents()

if incidents:

    st.dataframe(
        pd.DataFrame(incidents),
        use_container_width=True
    )

else:

    st.info(
        "No incidents recorded yet."
    )


# ---------------------------------------
# SOS HISTORY
# ---------------------------------------

st.divider()

st.header("🚨 SOS History")

sos_history = get_sos_history()

if sos_history:

    st.dataframe(
        pd.DataFrame(sos_history),
        use_container_width=True
    )

else:

    st.info(
        "No SOS records available yet."
    )


# ---------------------------------------
# GPS HISTORY
# ---------------------------------------

st.divider()

st.header("📍 GPS History")

locations = get_locations()

if locations:

    st.dataframe(
        pd.DataFrame(locations),
        use_container_width=True
    )

else:

    st.info(
        "No GPS records available yet."
    )


# ---------------------------------------
# FOOTER
# ---------------------------------------

st.divider()

st.caption(
    "Guardian Vision AI | Version S | "
    "Software-Based Development"
)
