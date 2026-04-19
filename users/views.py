import cv2
import numpy as np
import base64
import pickle
import os
import threading
import time
import platform
from datetime import datetime

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.conf import settings
from django.contrib import messages

from .models import FaceUser

# ✅ SAFE IMPORT (IMPORTANT FIX)
try:
    import face_recognition
except:
    face_recognition = None

from ultralytics import YOLO
import sounddevice as sd

# Load models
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

# Alarm
if platform.system() == "Windows":
    import winsound
    def play_alarm():
        global alarm_active, stop_alarm
        while alarm_active:
            winsound.Beep(1000, 500)
            if stop_alarm:
                break
else:
    from playsound import playsound
    def play_alarm():
        global alarm_active, stop_alarm
        while alarm_active:
            playsound("alarm.mp3")
            if stop_alarm:
                break

# Screenshot
def save_screenshot(frame, label="abnormal"):
    path = os.path.join(settings.BASE_DIR, 'static', 'screenshots')
    os.makedirs(path, exist_ok=True)
    filename = f"{label}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    cv2.imwrite(os.path.join(path, filename), frame)

# ================= REGISTER =================
def register(request):
    if request.method == 'POST':

        if face_recognition is None:
            return HttpResponse("❌ face_recognition not supported on server")

        name = request.POST['name']
        rollno = request.POST['rollno']
        gender = request.POST['gender']
        image_data = request.POST['captured_image']

        _, imgstr = image_data.split(';base64,')
        img = cv2.imdecode(np.frombuffer(base64.b64decode(imgstr), np.uint8), cv2.IMREAD_COLOR)

        face_locations = face_recognition.face_locations(img)

        if len(face_locations) != 1:
            messages.error(request, "Only one face allowed")
            return render(request, 'register.html')

        encoding = face_recognition.face_encodings(img, face_locations)[0]

        FaceUser.objects.create(
            name=name,
            rollno=rollno,
            gender=gender,
            face_encoding=pickle.dumps(encoding)
        )

        messages.success(request, "Registered")
    return render(request, 'register.html')

# ================= LOGIN =================
def login_view(request):
    if request.method == 'POST':

        if face_recognition is None:
            return HttpResponse("❌ face_recognition not supported")

        image_data = request.POST.get('captured_image')
        _, imgstr = image_data.split(';base64,')
        img = cv2.imdecode(np.frombuffer(base64.b64decode(imgstr), np.uint8), cv2.IMREAD_COLOR)

        faces = face_recognition.face_locations(img)
        if len(faces) != 1:
            return HttpResponse("❌ Only one face allowed")

        encoding = face_recognition.face_encodings(img)[0]

        for user in FaceUser.objects.all():
            stored = pickle.loads(user.face_encoding)
            if face_recognition.compare_faces([stored], encoding)[0]:
                return render(request, 'welcome.html', {'name': user.name})

        return HttpResponse("❌ Not recognized")

    return render(request, 'login.html')

# ================= USERS =================
def view_users(request):
    return render(request, 'view_users.html', {'users': FaceUser.objects.all()})

def delete_user(request, user_id):
    get_object_or_404(FaceUser, id=user_id).delete()
    return redirect('view_users')

# ================= SCREENSHOTS =================
def view_screenshots(request):
    folder = os.path.join(settings.BASE_DIR, 'static', 'screenshots')
    files = os.listdir(folder) if os.path.exists(folder) else []
    return render(request, 'screenshots.html', {'screenshots': files})

# ================= ADMIN =================
def admin_login(request):
    if request.method == 'POST':
        if request.POST['username'] == 'admin' and request.POST['password'] == 'admin':
            return redirect('success')
    return render(request, 'adminlogin.html')

def success_page(request):
    return render(request, 'success.html')

# ================= VIDEO =================
def video_list(request):
    folder = os.path.join(settings.BASE_DIR, 'static', 'recordings')
    files = [f for f in os.listdir(folder) if f.endswith('.avi')] if os.path.exists(folder) else []
    return render(request, 'video_list.html', {'video_files': files})

# ================= MONITOR =================
def start_exam_monitoring(request):

    if face_recognition is None:
        return HttpResponse("❌ face_recognition not supported")

    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()

    if not ret:
        return HttpResponse("Camera error")

    encodings = face_recognition.face_encodings(frame)
    if not encodings:
        return HttpResponse("Face not detected")

    encoding = encodings[0]

    match = False
    for user in FaceUser.objects.all():
        if face_recognition.compare_faces([pickle.loads(user.face_encoding)], encoding)[0]:
            match = True
            break

    if not match:
        return HttpResponse("Not recognized")

    return render(request, 'exam.html')

# ================= HOME =================
def home(request):
    return render(request, 'home.html')

def exam(request):
    return render(request, 'exam.html')