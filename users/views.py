
import cv2
import numpy as np
import face_recognition
import base64
import pickle
from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import FaceUser

from django.contrib import messages

def register(request):
    if request.method == 'POST':
        name = request.POST['name']
        rollno = request.POST['rollno']
        gender = request.POST['gender']
        image_data = request.POST['captured_image']

        # Decode base64 to image
        format, imgstr = image_data.split(';base64,') 
        img_bytes = base64.b64decode(imgstr)
        nparr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        face_locations = face_recognition.face_locations(img)
        if len(face_locations) != 1:
            messages.error(request, "Make sure only one face is visible in the webcam.")
            return render(request, 'register.html')

        face_encoding = face_recognition.face_encodings(img, face_locations)[0]
        encoded_data = pickle.dumps(face_encoding)

        FaceUser.objects.create(name=name, rollno=rollno, gender=gender, face_encoding=encoded_data)
        messages.success(request, "✅ Registration successful!")
        return render(request, 'register.html')

    return render(request, 'register.html')



from django.shortcuts import render
from django.http import HttpResponse
from .models import FaceUser
import base64
import cv2
import numpy as np
import face_recognition
import pickle

def login_view(request):
    if request.method == 'POST':
        image_data = request.POST.get('captured_image', None)
        if not image_data:
            return HttpResponse("❌ No image data received.")

        format, imgstr = image_data.split(';base64,')
        img_bytes = base64.b64decode(imgstr)
        nparr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        face_locations = face_recognition.face_locations(img)
        if len(face_locations) != 1:
            return HttpResponse("❌ Please make sure only one face is in view.")

        input_encoding = face_recognition.face_encodings(img)[0]

        users = FaceUser.objects.all()
        for user in users:
            stored_encoding = pickle.loads(user.face_encoding)
            match = face_recognition.compare_faces([stored_encoding], input_encoding, tolerance=0.5)
            if match[0]:
                # Success - render welcome page
                return render(request, 'welcome.html', {
                    'name': user.name,
                    'rollno': user.rollno
                })

        return HttpResponse("❌ Face not recognized.")

    return render(request, 'login.html')


from django.shortcuts import render, redirect, get_object_or_404
from .models import FaceUser

# Show all registered users
def view_users(request):
    users = FaceUser.objects.all()
    return render(request, 'view_users.html', {'users': users})

# Delete user by ID
def delete_user(request, user_id):
    user = get_object_or_404(FaceUser, id=user_id)
    user.delete()
    return redirect('view_users')  # redirect back to user list


import os
from django.conf import settings

def view_screenshots(request):
    screenshot_dir = os.path.join(settings.BASE_DIR, 'static', 'screenshots')
    screenshots = []

    if os.path.exists(screenshot_dir):
        for file in os.listdir(screenshot_dir):
            if file.endswith('.jpg') or file.endswith('.png'):
                screenshots.append(f'screenshots/{file}')  # relative path to static folder

    return render(request, 'screenshots.html', {'screenshots': screenshots})


def home(request):
    return render(request, 'home.html')

# login_app/views.py

from django.shortcuts import render, redirect

def admin_login(request):
    error = ''
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        if username == 'admin' and password == 'admin':
            return redirect('success')
        else:
            error = 'Invalid Credentials. Try again.'
    return render(request, 'adminlogin.html', {'error': error})

def success_page(request):
    return render(request, 'success.html')

from django.shortcuts import render
import os
from django.conf import settings

def video_list(request):
    # Path to the 'recordings' directory
    recordings_dir = os.path.join(settings.BASE_DIR, 'static', 'recordings')

    # List all video files in the directory
    video_files = [f for f in os.listdir(recordings_dir) if f.endswith('.avi')]

    # Pass the video files to the template
    return render(request, 'video_list.html', {'video_files': video_files})

from django.shortcuts import render, redirect
from django.http import HttpResponse
import cv2
import numpy as np
import threading
import time
import os
import platform
from datetime import datetime
import sounddevice as sd
from ultralytics import YOLO
from django.conf import settings
import face_recognition
import pickle

# Load YOLO model and cascades
model = YOLO('media/yolov8s.pt')
face_cascade = cv2.CascadeClassifier('media/haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier('media/haarcascade_eye.xml')

alarm_active = False
stop_alarm = False
noise_detected = False
frame_copy = None

screenshot_taken = {
    "person": False,
    "laptop": False,
    "cell phone": False,
    "noise": False
}

# Alarm functions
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

# Save screenshot
def save_screenshot(frame, label="abnormal"):
    screenshot_dir = os.path.join(settings.BASE_DIR, 'static', 'screenshots')
    os.makedirs(screenshot_dir, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{label}_{timestamp}.jpg"
    path = os.path.join(screenshot_dir, filename)
    cv2.imwrite(path, frame)
    print(f"📸 Screenshot saved: {path}")

# Audio monitoring
def monitor_audio(threshold_db=5):
    global noise_detected, screenshot_taken, frame_copy
    while True:
        duration = 1
        sample_rate = 44100
        audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='float64')
        sd.wait()
        volume_norm = np.linalg.norm(audio) * 10

        if volume_norm > threshold_db:
            noise_detected = True
            if not screenshot_taken["noise"] and frame_copy is not None:
                save_screenshot(frame_copy, "noise")
                screenshot_taken["noise"] = True
        else:
            noise_detected = False

def start_audio_monitoring():
    threading.Thread(target=monitor_audio, daemon=True).start()

# MAIN VIEW
def start_exam_monitoring(request):
    global alarm_active, stop_alarm, screenshot_taken, frame_copy, noise_detected

    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()

    if not ret or frame is None:
        cap.release()
        return HttpResponse("❌ Could not access camera.")

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.1, 5)

    if len(faces) != 1:
        cap.release()
        return HttpResponse("❌ Ensure only one face is visible.")

    # ✅ FIXED (SAFE ENCODING)
    encodings = face_recognition.face_encodings(frame)
    if len(encodings) == 0:
        cap.release()
        return HttpResponse("❌ Face not clearly detected.")

    face_encoding = encodings[0]

    # Face match
    users = FaceUser.objects.all()
    match_found = False

    for user in users:
        stored_encoding = pickle.loads(user.face_encoding)
        match = face_recognition.compare_faces([stored_encoding], face_encoding, tolerance=0.5)

        if match and match[0]:
            match_found = True
            break

    cap.release()

    if not match_found:
        return HttpResponse("❌ Face not recognized.")

    # Start monitoring
    cap = cv2.VideoCapture(0)
    start_time = time.time()
    abnormal_start_time = None

    screenshot_taken = {
        "person": False,
        "laptop": False,
        "cell phone": False,
        "noise": False
    }

    start_audio_monitoring()

    record_dir = os.path.join(settings.BASE_DIR, 'static', 'recordings')
    os.makedirs(record_dir, exist_ok=True)

    record_filename = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.avi"
    record_path = os.path.join(record_dir, record_filename)

    frame_width = int(cap.get(3))
    frame_height = int(cap.get(4))

    out = cv2.VideoWriter(record_path, cv2.VideoWriter_fourcc(*'XVID'), 20.0, (frame_width, frame_height))

    while True:
        ret, frame = cap.read()
        if not ret or frame is None:
            break

        frame_copy = frame.copy()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        frame_center_x = frame.shape[1] // 2

        results = model(frame, show=False)[0]
        boxes = results.boxes if results else []
        names = results.names if results else {}

        person_count = 0
        current_abnormalities = set()
        messages = []

        # Face direction
        faces = face_cascade.detectMultiScale(gray, 1.1, 5)
        for (x, y, w, h) in faces:
            if abs((x + w//2) - frame_center_x) > 100:
                messages.append("look properly")

        # Eye check
        eyes = eye_cascade.detectMultiScale(gray)
        for (ex, ey, ew, eh) in eyes:
            if abs((ex + ew//2) - frame_center_x) > 100:
                messages.append("look at me")

        # ✅ SAFE LOOP
        if boxes is not None and len(boxes) > 0:
            for box in boxes:
                cls_id = int(box.cls[0])
                label = names.get(cls_id, "unknown")

                if label == 'person':
                    person_count += 1

                if label in ['laptop', 'cell phone']:
                    current_abnormalities.add(label)
                    messages.append(label)

        # Noise alert
        if noise_detected:
            messages.append("noise")

        # Abnormal handling
        if current_abnormalities:
            if abnormal_start_time is None:
                abnormal_start_time = time.time()
                save_screenshot(frame)

            if not alarm_active:
                alarm_active = True
                stop_alarm = False
                threading.Thread(target=play_alarm, daemon=True).start()

            for label in current_abnormalities:
                if not screenshot_taken[label]:
                    save_screenshot(frame, label)
                    screenshot_taken[label] = True
        else:
            abnormal_start_time = None
            alarm_active = False
            stop_alarm = True

        out.write(frame)

        if abnormal_start_time and time.time() - abnormal_start_time >= 5:
            cap.release()
            out.release()
            return render(request, 'failed.html', {"video_path": f"recordings/{record_filename}"})

        if time.time() - start_time >= 120:
            cap.release()
            out.release()
            return render(request, 'completed.html', {"video_path": f"recordings/{record_filename}"})

    cap.release()
    out.release()
    return HttpResponse("Monitoring stopped")

def exam(request):
    return render(request, 'exam.html')