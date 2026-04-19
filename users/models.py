# face_auth/models.py

from django.db import models

class FaceUser(models.Model):
    name = models.CharField(max_length=100)
    rollno = models.CharField(max_length=50)
    gender = models.CharField(max_length=10)
    face_encoding = models.BinaryField()  # We'll store numpy array as bytes
    screenshots = models.TextField(null=True, blank=True)

    def __str__(self):
        
        return self.name


