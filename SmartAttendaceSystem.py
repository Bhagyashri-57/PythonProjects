
import cv2
import os
import csv
import json
import numpy as np
from datetime import datetime

# Project folders and files
DATASET = "dataset"
MODEL_FILE = "trainer.yml"
STUDENT_FILE = "students.json"
ATTENDANCE_FILE = "attendance.csv"

os.makedirs(DATASET, exist_ok=True)

# Load face detector
face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)


# Register a new student
def register_student():

    student_id = input("Enter Student ID: ").strip()
    name = input("Enter Student Name: ").strip()

    if not student_id or not name:
        print("ID and name cannot be empty!")
        return

    student_folder = os.path.join(DATASET, student_id)

    if os.path.exists(student_folder):
        print("Student ID already registered!")
        return

    os.makedirs(student_folder)

    students = {}

    if os.path.exists(STUDENT_FILE):
        with open(STUDENT_FILE, "r") as file:
            students = json.load(file)

    students[student_id] = name

    with open(STUDENT_FILE, "w") as file:
        json.dump(students, file, indent=4)

    camera = cv2.VideoCapture(0)

    count = 0

    print("Look at the camera.")
    print("Press Q to stop capturing.")

    while count < 30:

        ret, frame = camera.read()

        if not ret:
            print("Camera not available!")
            break

        gray = cv2.cvtColor(
            frame, cv2.COLOR_BGR2GRAY
        )

        faces = face_detector.detectMultiScale(
            gray, 1.3, 5
        )

        for (x, y, w, h) in faces:

            face = gray[y:y+h, x:x+w]

            face = cv2.resize(face, (200, 200))

            count += 1

            cv2.imwrite(
                f"{student_folder}/{count}.jpg",
                face
            )

            cv2.rectangle(
                frame, (x, y),
                (x+w, y+h), (0, 255, 0), 2
            )

        cv2.putText(
            frame,
            f"Images: {count}/30",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1, (0, 255, 0), 2
        )

        cv2.imshow("Student Registration", frame)

        if cv2.waitKey(100) & 0xFF == ord('q'):
            break

    camera.release()
    cv2.destroyAllWindows()

    print(f"Captured {count} face images.")


# Train the recognition model
def train_model():

    faces = []
    labels = []
    label_map = {}

    student_ids = sorted(os.listdir(DATASET))

    for label, student_id in enumerate(student_ids):

        folder = os.path.join(DATASET, student_id)

        if not os.path.isdir(folder):
            continue

        with open(STUDENT_FILE, "r") as file:
            students = json.load(file)

        if student_id not in students:
            continue

        label_map[str(label)] = {
            "id": student_id,
            "name": students[student_id]
        }

        for image_name in os.listdir(folder):

            image_path = os.path.join(
                folder, image_name
            )

            image = cv2.imread(
                image_path, cv2.IMREAD_GRAYSCALE
            )

            if image is not None:
                image = cv2.resize(image, (200, 200))
                faces.append(image)
                labels.append(label)

    if len(faces) == 0:
        print("No face images found. Register students first.")
        return

    recognizer = cv2.face.LBPHFaceRecognizer_create()

    recognizer.train(
        faces, np.array(labels)
    )

    recognizer.save(MODEL_FILE)

    with open("labels.json", "w") as file:
        json.dump(label_map, file, indent=4)

    print("Model trained successfully!")


# Mark attendance
def mark_attendance(student_id, name):

    today = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M:%S")

    file_exists = os.path.exists(ATTENDANCE_FILE)

    if file_exists:
        with open(ATTENDANCE_FILE, "r", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                if (row["Student ID"] == student_id
                        and row["Date"] == today):
                    return False

    with open(
        ATTENDANCE_FILE, "a", newline=""
    ) as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "Student ID",
                "Name",
                "Date",
                "Time",
                "Status"
            ])

        writer.writerow([
            student_id,
            name,
            today,
            current_time,
            "Present"
        ])

    print(f"Attendance marked for {name}")
    return True


# Start face recognition
def start_attendance():

    if not os.path.exists(MODEL_FILE):
        print("Train the model first!")
        return

    if not os.path.exists("labels.json"):
        print("Student labels not found!")
        return

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(MODEL_FILE)

    with open("labels.json", "r") as file:
        label_map = json.load(file)

    camera = cv2.VideoCapture(0)

    print("Attendance system started.")
    print("Press Q to quit.")

    while True:

        ret, frame = camera.read()

        if not ret:
            break

        gray = cv2.cvtColor(
            frame, cv2.COLOR_BGR2GRAY
        )

        faces = face_detector.detectMultiScale(
            gray, 1.3, 5
        )

        for (x, y, w, h) in faces:

            face = gray[y:y+h, x:x+w]
            face = cv2.resize(face, (200, 200))

            label, confidence = recognizer.predict(face)

            if confidence < 65 and str(label) in label_map:

                student = label_map[str(label)]

                student_id = student["id"]
                name = student["name"]

                text = name

                mark_attendance(student_id, name)

                color = (0, 255, 0)

            else:
                text = "Unknown"
                color = (0, 0, 255)

            cv2.rectangle(
                frame, (x, y),
                (x+w, y+h), color, 2
            )

            cv2.putText(
                frame, text,
                (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8, color, 2
            )

        cv2.imshow("Face Recognition Attendance", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    camera.release()
    cv2.destroyAllWindows()


# Main menu
while True:

    print("\n===== SMART ATTENDANCE SYSTEM =====")
    print("1. Register Student")
    print("2. Train Face Recognition Model")
    print("3. Start Attendance")
    print("4. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        register_student()

    elif choice == "2":
        train_model()

    elif choice == "3":
        start_attendance()

    elif choice == "4":
        print("Thank you!")
        break

    else:
        print("Invalid choice. Try again.")
