
import cv2
import time
from pathlib import Path
from datetime import datetime

from yolo_service import detect_people


# Automatically create recordings folder
VIDEO_DIR = Path(__file__).resolve().parent / "recordings"
VIDEO_DIR.mkdir(exist_ok=True)


def record_webcam_video(duration=15, preview=None, progress=None):

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        return None, "Unable to access laptop webcam. Check camera permission."

    success, frame = camera.read()

    if not success:
        camera.release()
        return None, "Unable to capture webcam frame."

    height, width = frame.shape[:2]

    filename = (
        "guardian_emergency_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
        + ".avi"
    )

    filepath = VIDEO_DIR / filename

    writer = cv2.VideoWriter(
        str(filepath),
        cv2.VideoWriter_fourcc(*"XVID"),
        20.0,
        (width, height)
    )

    if not writer.isOpened():
        camera.release()
        return None, "Unable to create video file."

    start_time = time.time()
    frame_count = 0
    maximum_person_count = 0

    try:

        while time.time() - start_time < duration:

            success, frame = camera.read()

            if not success:
                break

            # YOLO person detection
            frame, person_count = detect_people(frame)

            maximum_person_count = max(
                maximum_person_count,
                person_count
            )

            # Add detection information to video
            cv2.putText(
                frame,
                f"People detected: {person_count}",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2
            )

            # Save processed video
            writer.write(frame)
            frame_count += 1

            # Show webcam preview in Streamlit
            if preview is not None:
                rgb_frame = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                preview.image(
                    rgb_frame,
                    channels="RGB",
                    use_container_width=True
                )

            # Update recording progress
            if progress is not None:
                percentage = min(
                    int((time.time() - start_time) / duration * 100),
                    100
                )

                progress.progress(percentage)

    finally:

        camera.release()
        writer.release()

        if preview is not None:
            preview.empty()

        if progress is not None:
            progress.empty()

    if (
        frame_count > 0
        and filepath.exists()
        and filepath.stat().st_size > 0
    ):
        return str(filepath), (
            f"Video recorded successfully. "
            f"Maximum people detected in a frame: {maximum_person_count}."
        )

    return None, "Recording failed."


def test_webcam():

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        return False, "Laptop webcam could not be opened."

    success, frame = camera.read()
    camera.release()

    if success:
        return True, "Laptop webcam is working."

    return False, "Webcam opened but could not capture a frame."
