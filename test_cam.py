import cv2

# Load face detector
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# Webcam
cam = cv2.VideoCapture(0)

while True:
    ret, frame = cam.read()

    # Convert ke grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect wajah
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )

    # Kotak wajah
    for (x, y, w, h) in faces:
        cv2.rectangle(
            frame,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            2
        )

    # Tampilkan
    cv2.imshow("Face Detection", frame)

    # ESC untuk keluar
    if cv2.waitKey(1) == 27:
        break

cam.release()
cv2.destroyAllWindows()