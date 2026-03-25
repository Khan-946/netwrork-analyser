from django.db import models

class Packet(models.Model):

    source_ip = models.CharField(max_length=50)
    destination_ip = models.CharField(max_length=50)
    protocol = models.CharField(max_length=10)
    timestamp = models.DateTimeField(auto_now_add=True)