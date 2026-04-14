from ultralytics import YOLO

model = YOLO("yolov8l.pt")

def detect_object(image_path):
    results = model(image_path)

    best_label = None
    best_conf = 0

    for r in results:
        for box in r.boxes:
            conf = float(box.conf[0])
            cls = int(box.cls[0])

            if conf > best_conf:
                best_conf = conf
                best_label = model.names[cls]

    return best_label