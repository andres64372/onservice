from django.db import models

from datetime import timedelta

class Journey(models.Model):
    flight_number = models.CharField(max_length=6)
    origin = models.CharField(max_length=3)
    destination = models.CharField(max_length=3)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()

    @property
    def duration(self) -> timedelta:
        return self.departure_time - self.arrival_time

    class Meta:
        verbose_name = "Vuelo"
        verbose_name_plural = "Vuelos"

    def __str__(self):
        return f"{self.flight_number} from {self.departure_time} to {self.arrival_time}"
