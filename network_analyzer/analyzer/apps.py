from django.apps import AppConfig
import threading
from .packet_capture import start_sniffing

class AnalyzerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'analyzer'

    def ready(self):
        thread = threading.Thread(target=start_sniffing)
        thread.daemon = True
        thread.start()