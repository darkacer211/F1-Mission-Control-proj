from django.db import models

class FlightLog(models.Model):
    file = models.FileField(upload_to='flight_logs/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    filename = models.CharField(max_length=255, blank=True)
    
    # Analysis results
    stability_score = models.FloatField(null=True, blank=True)
    is_critical = models.BooleanField(default=False) # Gap < 5mm
    is_unstable = models.BooleanField(default=False) # Rapid velocity variance
    anomalies = models.JSONField(default=list) # List of anomaly details
    
    def __str__(self):
        return self.filename or f"FlightLog {self.id}"
