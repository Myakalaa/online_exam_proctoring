


# import cv2
# from ultralytics import YOLO
# import threading
# import time
# import platform
# from datetime import datetime
# import os
# import numpy as np
# import sounddevice as sd

# # Load YOLO model
# model = YOLO('media/yolov8s.pt')

# # Alarm control
# alarm_active = False
# stop_alarm = False
# noise_detected = False  # Flag for background noise

# # Screenshot tracking
# screenshot_taken = {
#     "person": False,
#     "laptop": False,
#     "cell phone": False,
#     "noise": False
# }

# # Create folder for screenshots
# os.makedirs("screenshots", exist_ok=True)

# # Platform-specific alarm
# if platform.system() == "Windows":
#     import winsound

#     def play_alarm():
#         global alarm_active, stop_alarm
#         end_time = time.time() + 20
#         while alarm_active and time.time() < end_time:
#             winsound.Beep(1000, 500)
#             time.sleep(0.5)
#             if stop_alarm:
#                 break
# else:
#     from playsound import playsound

#     def play_alarm():
#         global alarm_active, stop_alarm
#         end_time = time.time() + 20
#         while alarm_active and time.time() < end_time:
#             playsound("alarm.mp3")
#             if stop_alarm:
#                 break

# # Audio monitoring thread
# def monitor_audio(threshold_db=25):
#     global alarm_active, stop_alarm, screenshot_taken, frame_copy, noise_detected
#     while True:
#         duration = 1
#         sample_rate = 44100
#         audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='float64')
#         sd.wait()
#         volume_norm = np.linalg.norm(audio) * 10
#         if volume_norm > threshold_db:
#             print("⚠️ Abnormal Sound Detected:", volume_norm)
#             noise_detected = True
#             if not alarm_active:
#                 alarm_active = True
#                 stop_alarm = False
#                 threading.Thread(target=play_alarm, daemon=True).start()
#             if not screenshot_taken["noise"]:
#                 timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
#                 filename = f"screenshots/noise_{timestamp}.jpg"
#                 if 'frame_copy' in globals():
#                     cv2.imwrite(filename, frame_copy)
#                 screenshot_taken["noise"] = True
#         else:
#             noise_detected = False

# # Start audio detection
# threading.Thread(target=monitor_audio, daemon=True).start()

# # Open webcam
# cap = cv2.VideoCapture(0)

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     frame_copy = frame.copy()
#     results = model(frame)[0]
#     boxes = results.boxes
#     names = results.names

#     person_count = 0
#     abnormal_present = False
#     messages = []
#     current_abnormalities = set()

#     for box in boxes:
#         cls_id = int(box.cls[0])
#         label = names[cls_id]
#         conf = float(box.conf[0])
#         x1, y1, x2, y2 = map(int, box.xyxy[0])

#         if label == 'person':
#             person_count += 1

#         if label in ['laptop', 'cell phone']:
#             current_abnormalities.add(label)
#             messages.append(label)
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1 - 10),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

#     if person_count > 1:
#         current_abnormalities.add("person")
#         messages.append("Multiple Persons")
#         for box in boxes:
#             cls_id = int(box.cls[0])
#             if names[cls_id] == 'person':
#                 x1, y1, x2, y2 = map(int, box.xyxy[0])
#                 conf = float(box.conf[0])
#                 cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
#                 cv2.putText(frame, f"person {conf:.2f}", (x1, y1 - 10),
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

#     if current_abnormalities:
#         abnormal_present = True
#         cv2.putText(frame, "⚠️ Abnormal Event: " + ", ".join(messages),
#                     (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

#         if not alarm_active:
#             alarm_active = True
#             stop_alarm = False
#             threading.Thread(target=play_alarm, daemon=True).start()

#         for label in current_abnormalities:
#             if not screenshot_taken[label]:
#                 timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
#                 filename = f"screenshots/{label}_{timestamp}.jpg"
#                 cv2.imwrite(filename, frame_copy)
#                 print(f"📸 Screenshot taken for {label}: {filename}")
#                 screenshot_taken[label] = True

#     if noise_detected:
#         cv2.putText(frame, "⚠️ Background Noise Detected", (20, 70),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

#     if not current_abnormalities and not noise_detected:
#         if alarm_active:
#             stop_alarm = True
#             alarm_active = False

#     cv2.imshow("YOLOv8 Online Exam Monitor", frame)

#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break

# stop_alarm = True
# cap.release()
# cv2.destroyAllWindows()

# import cv2
# from ultralytics import YOLO
# import threading
# import time
# import platform
# from datetime import datetime
# import os
# import numpy as np
# import sounddevice as sd

# # Load YOLO model
# model = YOLO('media/yolov8s.pt')

# # Alarm control
# alarm_active = False
# stop_alarm = False

# # Screenshot tracking
# screenshot_taken = {
#     "person": False,
#     "laptop": False,
#     "cell phone": False,
#     "noise": False
# }

# # Create folder for screenshots
# os.makedirs("screenshots", exist_ok=True)

# # Platform-specific alarm
# if platform.system() == "Windows":
#     import winsound
#     def play_alarm():
#         global alarm_active, stop_alarm
#         end_time = time.time() + 20
#         while alarm_active and time.time() < end_time:
#             winsound.Beep(1000, 500)
#             time.sleep(0.5)
#             if stop_alarm:
#                 break
# else:
#     from playsound import playsound
#     def play_alarm():
#         global alarm_active, stop_alarm
#         end_time = time.time() + 20
#         while alarm_active and time.time() < end_time:
#             playsound("alarm.mp3")
#             if stop_alarm:
#                 break

# # Load Haar Cascade for face and eye detection from the 'media' folder
# face_cascade = cv2.CascadeClassifier('media/haarcascade_frontalface_default.xml')
# eye_cascade = cv2.CascadeClassifier('media/haarcascade_eye.xml')

# # Check if cascades are loaded correctly
# if face_cascade.empty():
#     print("Error loading face cascade!")
# else:
#     print("Face cascade loaded successfully.")

# if eye_cascade.empty():
#     print("Error loading eye cascade!")
# else:
#     print("Eye cascade loaded successfully.")

# # Audio monitoring thread
# def monitor_audio(threshold_db=5):
#     global alarm_active, stop_alarm, screenshot_taken, frame_copy
#     while True:
#         duration = 1
#         sample_rate = 44100
#         audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='float64')
#         sd.wait()
#         volume_norm = np.linalg.norm(audio) * 10
#         if volume_norm > threshold_db:
#             print("⚠️ Abnormal Sound Detected:", volume_norm)
#             if not alarm_active:
#                 alarm_active = True
#                 stop_alarm = False
#                 threading.Thread(target=play_alarm, daemon=True).start()
#             if not screenshot_taken["noise"]:
#                 timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
#                 filename = f"screenshots/noise_{timestamp}.jpg"
#                 if 'frame_copy' in globals():
#                     cv2.imwrite(filename, frame_copy)
#                 screenshot_taken["noise"] = True

# # Start audio detection
# threading.Thread(target=monitor_audio, daemon=True).start()

# # Open webcam
# cap = cv2.VideoCapture(0)

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     frame_copy = frame.copy()
#     gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
#     # Detect faces
#     faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
    
#     # Draw rectangle around faces
#     for (x, y, w, h) in faces:
#         cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

#         # Detect eyes within each face
#         roi_gray = gray[y:y+h, x:x+w]
#         eyes = eye_cascade.detectMultiScale(roi_gray)
#         for (ex, ey, ew, eh) in eyes:
#             cv2.rectangle(frame, (x+ex, y+ey), (x+ex+ew, y+ey+eh), (0, 255, 0), 2)
    
#     results = model(frame)[0]
#     boxes = results.boxes
#     names = results.names

#     person_count = 0
#     abnormal_present = False
#     messages = []
#     current_abnormalities = set()

#     for box in boxes:
#         cls_id = int(box.cls[0])
#         label = names[cls_id]
#         conf = float(box.conf[0])
#         x1, y1, x2, y2 = map(int, box.xyxy[0])

#         if label == 'person':
#             person_count += 1

#         if label in ['laptop', 'cell phone']:
#             current_abnormalities.add(label)
#             messages.append(label)
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1 - 10),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

#     if person_count > 1:
#         current_abnormalities.add("person")
#         messages.append("Multiple Persons")
#         for box in boxes:
#             cls_id = int(box.cls[0])
#             if names[cls_id] == 'person':
#                 x1, y1, x2, y2 = map(int, box.xyxy[0])
#                 conf = float(box.conf[0])
#                 cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
#                 cv2.putText(frame, f"person {conf:.2f}", (x1, y1 - 10),
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

#     if current_abnormalities:
#         abnormal_present = True
#         cv2.putText(frame, "⚠️ Abnormal Event: " + ", ".join(messages),
#                     (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

#         if not alarm_active:
#             alarm_active = True
#             stop_alarm = False
#             threading.Thread(target=play_alarm, daemon=True).start()

#         for label in current_abnormalities:
#             if not screenshot_taken[label]:
#                 timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
#                 filename = f"screenshots/{label}_{timestamp}.jpg"
#                 cv2.imwrite(filename, frame_copy)
#                 print(f"📸 Screenshot taken for {label}: {filename}")
#                 screenshot_taken[label] = True

#     else:
#         if alarm_active:
#             stop_alarm = True
#             alarm_active = False

#     cv2.imshow("YOLOv8 Online Exam Monitor", frame)

#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break

# stop_alarm = True
# cap.release()
# cv2.destroyAllWindows()



# import cv2
# from ultralytics import YOLO
# import threading
# import time
# import platform
# from datetime import datetime
# import os
# import numpy as np
# import sounddevice as sd

# # Load YOLO model
# model = YOLO('media/yolov8s.pt')

# # Load face and eye cascade classifiers
# face_cascade = cv2.CascadeClassifier('media/haarcascade_frontalface_default.xml')
# eye_cascade = cv2.CascadeClassifier('media/haarcascade_eye.xml')

# # Alarm control
# alarm_active = False
# stop_alarm = False

# # Screenshot tracking
# screenshot_taken = {
#     "person": False,
#     "laptop": False,
#     "cell phone": False,
#     "noise": False
# }

# # Create folder for screenshots
# os.makedirs("screenshots", exist_ok=True)

# # Platform-specific alarm
# if platform.system() == "Windows":
#     import winsound
#     def play_alarm():
#         global alarm_active, stop_alarm
#         end_time = time.time() + 20
#         while alarm_active and time.time() < end_time:
#             winsound.Beep(1000, 500)
#             time.sleep(0.5)
#             if stop_alarm:
#                 break
# else:
#     from playsound import playsound
#     def play_alarm():
#         global alarm_active, stop_alarm
#         end_time = time.time() + 20
#         while alarm_active and time.time() < end_time:
#             playsound("alarm.mp3")
#             if stop_alarm:
#                 break

# # Audio monitoring thread
# def monitor_audio(threshold_db=5):
#     global alarm_active, stop_alarm, screenshot_taken, frame_copy
#     while True:
#         duration = 1
#         sample_rate = 44100
#         audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='float64')
#         sd.wait()
#         volume_norm = np.linalg.norm(audio) * 10
#         if volume_norm > threshold_db:
#             print("⚠️ Abnormal Sound Detected:", volume_norm)
#             if not alarm_active:
#                 alarm_active = True
#                 stop_alarm = False
#                 threading.Thread(target=play_alarm, daemon=True).start()
#             if not screenshot_taken["noise"]:
#                 timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
#                 filename = f"screenshots/noise_{timestamp}.jpg"
#                 if 'frame_copy' in globals():
#                     cv2.imwrite(filename, frame_copy)
#                 screenshot_taken["noise"] = True

# # Start audio detection
# threading.Thread(target=monitor_audio, daemon=True).start()

# # Open webcam
# cap = cv2.VideoCapture(0)

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     frame_copy = frame.copy()

#     # Get the center of the frame (for head/eye position comparison)
#     frame_center_x = frame.shape[1] // 2

#     results = model(frame)[0]
#     boxes = results.boxes
#     names = results.names

#     person_count = 0
#     abnormal_present = False
#     messages = []
#     current_abnormalities = set()

#     # Convert the image to grayscale for face and eye detection
#     gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

#     # Detect faces
#     faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

#     for (x, y, w, h) in faces:
#         # Check if head position is too far to the left or right
#         head_center_x = x + w // 2

#         # Check for head turned left or right
#         if head_center_x < frame_center_x - 100:  # Too far left
#             messages.append("look properly") #Head Turned Left
#             cv2.putText(frame, "⚠️ look properly", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
#         elif head_center_x > frame_center_x + 100:  # Too far right
#             messages.append("look properly") #Head Turned Right
#             cv2.putText(frame, "⚠️ look properly", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

#     # Detect eyes (no bounding boxes drawn for eyes)
#     eyes = eye_cascade.detectMultiScale(gray)

#     for (ex, ey, ew, eh) in eyes:
#         # Check if eyes are too far to the left or right
#         eye_center_x = ex + ew // 2
#         if eye_center_x < frame_center_x - 100:  # Too far left
#             messages.append("look at me")
#             cv2.putText(frame, "⚠️ look at me", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
#         elif eye_center_x > frame_center_x + 100:  # Too far right
#             messages.append("look at me")
#             cv2.putText(frame, "⚠️ look at me", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

#     # Detect abnormal events like multiple persons, laptops, and phones
#     for box in boxes:
#         cls_id = int(box.cls[0])
#         label = names[cls_id]
#         conf = float(box.conf[0])
#         x1, y1, x2, y2 = map(int, box.xyxy[0])

#         if label == 'person':
#             person_count += 1

#         if label in ['laptop', 'cell phone']:
#             current_abnormalities.add(label)
#             messages.append(label)
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

#     if person_count > 1:
#         current_abnormalities.add("person")
#         messages.append("Multiple Persons")
#         for box in boxes:
#             cls_id = int(box.cls[0])
#             if names[cls_id] == 'person':
#                 x1, y1, x2, y2 = map(int, box.xyxy[0])
#                 conf = float(box.conf[0])
#                 cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
#                 cv2.putText(frame, f"person {conf:.2f}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

#     if current_abnormalities:
#         abnormal_present = True
#         cv2.putText(frame, "⚠️ Abnormal Event: " + ", ".join(messages), (20, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

#         if not alarm_active:
#             alarm_active = True
#             stop_alarm = False
#             threading.Thread(target=play_alarm, daemon=True).start()

#         for label in current_abnormalities:
#             if not screenshot_taken[label]:
#                 timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
#                 filename = f"screenshots/{label}_{timestamp}.jpg"
#                 cv2.imwrite(filename, frame_copy)
#                 print(f"📸 Screenshot taken for {label}: {filename}")
#                 screenshot_taken[label] = True
#     else:
#         if alarm_active:
#             stop_alarm = True
#             alarm_active = False

#     cv2.imshow("YOLOv8 Online Exam Monitor", frame)

#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break

# stop_alarm = True
# cap.release()
# cv2.destroyAllWindows()


import cv2
from ultralytics import YOLO
import threading
import time
import platform
from datetime import datetime
import os
import numpy as np
import sounddevice as sd

# Load YOLO model
model = YOLO('media/yolov8s.pt')

# Load face and eye cascade classifiers
face_cascade = cv2.CascadeClassifier('media/haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier('media/haarcascade_eye.xml')

# Alarm control
alarm_active = False
stop_alarm = False

# Screenshot tracking
screenshot_taken = {
    "person": False,
    "laptop": False,
    "cell phone": False,
    "noise": False
}

# Create folder for screenshots
os.makedirs("screenshots", exist_ok=True)

# Platform-specific alarm
if platform.system() == "Windows":
    import winsound
    def play_alarm():
        global alarm_active, stop_alarm
        end_time = time.time() + 20
        while alarm_active and time.time() < end_time:
            winsound.Beep(1000, 500)
            time.sleep(0.5)
            if stop_alarm:
                break
else:
    from playsound import playsound
    def play_alarm():
        global alarm_active, stop_alarm
        end_time = time.time() + 20
        while alarm_active and time.time() < end_time:
            playsound("alarm.mp3")
            if stop_alarm:
                break

# Audio monitoring thread
def monitor_audio(threshold_db=5):
    global alarm_active, stop_alarm, screenshot_taken, frame_copy
    while True:
        duration = 1
        sample_rate = 44100
        audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='float64')
        sd.wait()
        volume_norm = np.linalg.norm(audio) * 10
        if volume_norm > threshold_db:
            print("⚠️ Abnormal Sound Detected:", volume_norm)
            if not alarm_active:
                alarm_active = True
                stop_alarm = False
                threading.Thread(target=play_alarm, daemon=True).start()
            if not screenshot_taken["noise"]:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"screenshots/noise_{timestamp}.jpg"
                if 'frame_copy' in globals():
                    cv2.imwrite(filename, frame_copy)
                screenshot_taken["noise"] = True

# Start audio detection
threading.Thread(target=monitor_audio, daemon=True).start()

# Open webcam
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_copy = frame.copy()

    # Get the center of the frame (for head/eye position comparison)
    frame_center_x = frame.shape[1] // 2

    results = model(frame)[0]
    boxes = results.boxes
    names = results.names

    person_count = 0
    abnormal_present = False
    messages = []
    current_abnormalities = set()

    # Convert the image to grayscale for face and eye detection
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect faces
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

    for (x, y, w, h) in faces:
        # Check if head position is too far to the left or right
        head_center_x = x + w // 2

        # Check for head turned left or right
        if head_center_x < frame_center_x - 100:  # Too far left
            messages.append("look properly") #Head Turned Left
            cv2.putText(frame, "⚠️ look properly", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        elif head_center_x > frame_center_x + 100:  # Too far right
            messages.append("look properly") #Head Turned Right
            cv2.putText(frame, "⚠️ look properly", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    # Detect eyes (no bounding boxes drawn for eyes)
    eyes = eye_cascade.detectMultiScale(gray)

    for (ex, ey, ew, eh) in eyes:
        # Check if eyes are too far to the left or right
        eye_center_x = ex + ew // 2
        if eye_center_x < frame_center_x - 100:  # Too far left
            messages.append("look at me")
            cv2.putText(frame, "⚠️ look at me", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        elif eye_center_x > frame_center_x + 100:  # Too far right
            messages.append("look at me")
            cv2.putText(frame, "⚠️ look at me", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    # Detect abnormal events like multiple persons, laptops, and phones
    for box in boxes:
        cls_id = int(box.cls[0])
        label = names[cls_id]
        conf = float(box.conf[0])
        x1, y1, x2, y2 = map(int, box.xyxy[0])

        if label == 'person':
            person_count += 1

        if label in ['laptop', 'cell phone']:
            current_abnormalities.add(label)
            messages.append(label)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    if person_count > 1:
        current_abnormalities.add("person")
        messages.append("Multiple Persons")
        for box in boxes:
            cls_id = int(box.cls[0])
            if names[cls_id] == 'person':
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                conf = float(box.conf[0])
                cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
                cv2.putText(frame, f"person {conf:.2f}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

    if current_abnormalities:
        abnormal_present = True
        cv2.putText(frame, "⚠️ Abnormal Event: " + ", ".join(messages), (20, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        if not alarm_active:
            alarm_active = True
            stop_alarm = False
            threading.Thread(target=play_alarm, daemon=True).start()

        for label in current_abnormalities:
            if not screenshot_taken[label]:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"screenshots/{label}_{timestamp}.jpg"
                cv2.imwrite(filename, frame_copy)
                print(f"📸 Screenshot taken for {label}: {filename}")
                screenshot_taken[label] = True
    else:
        if person_count == 0:  # If no person is detected, alert
            messages.append("⚠️ No person detected!")
            cv2.putText(frame, "⚠️ No person detected!", (20, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        if alarm_active:
            stop_alarm = True
            alarm_active = False

    cv2.imshow("YOLOv8 Online Exam Monitor", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

stop_alarm = True
cap.release()
cv2.destroyAllWindows()
