

# from django.shortcuts import render
# import cv2
# import numpy as np
# import threading
# import time
# import os
# import platform
# from datetime import datetime
# import sounddevice as sd
# from ultralytics import YOLO
# from django.conf import settings

# # Load YOLO model and cascades
# model = YOLO('media/yolov8s.pt')
# face_cascade = cv2.CascadeClassifier('media/haarcascade_frontalface_default.xml')
# eye_cascade = cv2.CascadeClassifier('media/haarcascade_eye.xml')

# alarm_active = False
# stop_alarm = False
# screenshot_taken = {
#     "person": False,
#     "laptop": False,
#     "cell phone": False,
#     "noise": False
# }

# # Alarm functions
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

# # Save screenshot function
# def save_screenshot(frame, label="abnormal"):
#     screenshot_dir = os.path.join(settings.BASE_DIR, 'static', 'screenshots')
#     os.makedirs(screenshot_dir, exist_ok=True)
#     timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
#     filename = f"{label}_{timestamp}.jpg"
#     path = os.path.join(screenshot_dir, filename)
#     cv2.imwrite(path, frame)
#     print(f"📸 Screenshot saved: {path}")

# # Audio monitoring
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
#                 save_screenshot(frame_copy, "noise")
#                 screenshot_taken["noise"] = True

# # Start audio monitoring
# def start_audio_monitoring():
#     threading.Thread(target=monitor_audio, daemon=True).start()

# # Main monitoring view
# def start_exam_monitoring(request):
#     global alarm_active, stop_alarm, screenshot_taken, frame_copy

#     cap = cv2.VideoCapture(0)
#     start_time = time.time()
#     abnormal_start_time = None
#     screenshot_taken = {
#         "person": False,
#         "laptop": False,
#         "cell phone": False,
#         "noise": False
#     }

#     start_audio_monitoring()

#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             break

#         frame_copy = frame.copy()
#         gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
#         frame_center_x = frame.shape[1] // 2

#         results = model(frame)[0]
#         boxes = results.boxes
#         names = results.names

#         person_count = 0
#         abnormal_present = False
#         messages = []
#         current_abnormalities = set()

#         # Face direction check
#         faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
#         for (x, y, w, h) in faces:
#             head_center_x = x + w // 2
#             if head_center_x < frame_center_x - 100 or head_center_x > frame_center_x + 100:
#                 messages.append("look properly")
#                 cv2.putText(frame, "⚠️ look properly", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

#         # Eye direction check
#         eyes = eye_cascade.detectMultiScale(gray)
#         for (ex, ey, ew, eh) in eyes:
#             eye_center_x = ex + ew // 2
#             if eye_center_x < frame_center_x - 100 or eye_center_x > frame_center_x + 100:
#                 messages.append("look at me")
#                 cv2.putText(frame, "⚠️ look at me", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

#         for box in boxes:
#             cls_id = int(box.cls[0])
#             label = names[cls_id]
#             conf = float(box.conf[0])
#             x1, y1, x2, y2 = map(int, box.xyxy[0])

#             if label == 'person':
#                 person_count += 1

#             if label in ['laptop', 'cell phone']:
#                 current_abnormalities.add(label)
#                 messages.append(label)
#                 cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#                 cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

#         if person_count > 1:
#             current_abnormalities.add("person")
#             messages.append("Multiple Persons")
#             for box in boxes:
#                 cls_id = int(box.cls[0])
#                 if names[cls_id] == 'person':
#                     x1, y1, x2, y2 = map(int, box.xyxy[0])
#                     conf = float(box.conf[0])
#                     cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
#                     cv2.putText(frame, f"person {conf:.2f}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

#         # Handle abnormalities
#         if current_abnormalities:
#             abnormal_present = True
#             cv2.putText(frame, "⚠️ Abnormal: " + ", ".join(messages), (20, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

#             if abnormal_start_time is None:
#                 abnormal_start_time = time.time()
#                 save_screenshot(frame)

#             if not alarm_active:
#                 alarm_active = True
#                 stop_alarm = False
#                 threading.Thread(target=play_alarm, daemon=True).start()

#             for label in current_abnormalities:
#                 if not screenshot_taken[label]:
#                     save_screenshot(frame, label)
#                     screenshot_taken[label] = True
#         else:
#             abnormal_start_time = None
#             if person_count == 0:
#                 cv2.putText(frame, "⚠️ No person detected!", (20, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
#             if alarm_active:
#                 stop_alarm = True
#                 alarm_active = False

#         # Timeout conditions
#         if abnormal_start_time and time.time() - abnormal_start_time >= 5:
#             cap.release()
#             cv2.destroyAllWindows()
#             return render(request, 'failed.html')

#         if time.time() - start_time >= 60:
#             cap.release()
#             cv2.destroyAllWindows()
#             return render(request, 'completed.html')

#         cv2.imshow("Exam Monitoring", frame)
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             cap.release()
#             cv2.destroyAllWindows()
#             return render(request, 'stopped_by_user.html')




## code only for face recognition during exam




# import base64
# import cv2
# import numpy as np
# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# import face_recognition
# from datetime import datetime
# import os
# import json

# @csrf_exempt
# def start_exam(request):
#     if request.method == "POST":
#         data = json.loads(request.body)
#         image_data = data.get("image")

#         if image_data:
#             # Remove base64 header
#             format, imgstr = image_data.split(';base64,')
#             img_data = base64.b64decode(imgstr)
#             nparr = np.frombuffer(img_data, np.uint8)
#             img_np = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

#             rgb_frame = cv2.cvtColor(img_np, cv2.COLOR_BGR2RGB)
#             face_locations = face_recognition.face_locations(rgb_frame)
#             face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

#             if face_encodings:
#                 known_faces = get_registered_faces()  # You should define this
#                 matches = face_recognition.compare_faces(known_faces, face_encodings[0])

#                 if True in matches:
#                     return JsonResponse({"status": "recognized", "message": "User recognized!"})
#                 else:
#                     filename = f"unknown_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
#                     path = os.path.join('media/screenshots/', filename)
#                     cv2.imwrite(path, img_np)
#                     return JsonResponse({"status": "not_recognized", "message": "Unrecognized face!"})
#             else:
#                 return JsonResponse({"status": "no_face", "message": "No face detected!"})

#     return render(request, "start_exam.html")
