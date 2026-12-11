
import cv2
from ultralytics import YOLO

# Lightweight YOLO model.
# The model file downloads automatically on its first use.
model = YOLO("yolov8n.pt")


def detect_people(frame):
    results = model.predict(
        frame,
        classes=[0],       # Class 0 = person
        conf=0.45,
        verbose=False
    )

    person_count = 0

    for result in results:
        for box in result.boxes:
            person_count += 1

            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

            cv2.rectangle(
                frame, (x1, y1), (x2, y2),
                (0, 255, 0), 2
            )

            cv2.putText(
                frame,
                "Person",
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

    return frame, person_count
