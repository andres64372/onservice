from datetime import datetime, timedelta, time
from django.core.management.base import BaseCommand
from django.utils.timezone import make_aware
from journeys.models import Journey
import random

class Command(BaseCommand):
    help = "Seed database with airports and realistic flight schedules"

    def handle(self, *args, **options):
        self.stdout.write("📆 Seeding flights...")
        self.create_flights()

        self.stdout.write(self.style.SUCCESS("✅ Database seeded successfully"))

    def create_flights(self):

        start_date = datetime(2026, 2, 2)
        days = 7

        routes = {
            ("MDE", "BOG"): {
                "hours": [6, 7, 8, 10, 12, 14, 16, 18, 19, 20, 21, 22],
                "duration": 1,
            },
            ("BOG", "MDE"): {
                "hours": [6, 7, 9, 11, 13, 15, 17, 18, 20, 21, 22, 23],
                "duration": 1,
            },
            ("BOG", "CTG"): {
                "hours": [7, 9, 11, 13, 15, 17, 19, 21],
                "duration": 1.5,
            },
            ("CTG", "BOG"): {
                "hours": [6, 8, 10, 12, 14, 16, 18, 20],
                "duration": 1.5,
            },
            ("BOG", "CLO"): {
                "hours": [6, 8, 10, 12, 14, 16, 18, 20],
                "duration": 1,
            },
            ("CLO", "BOG"): {
                "hours": [7, 9, 11, 13, 15, 17, 19, 21],
                "duration": 1,
            },
            ("BOG", "MIA"): {
                "hours": [7, 14, 22],
                "duration": 3.5,
            },
            ("MIA", "BOG"): {
                "hours": [6, 13, 21],
                "duration": 3.5,
            },
            ("MDE", "MIA"): {
                "hours": [9, 21],
                "duration": 3.75,
            },
            ("MIA", "MDE"): {
                "hours": [6, 18],
                "duration": 3.75,
            },
            ("BOG", "MAD"): {
                "hours": [21],
                "duration": 10,
            },
            ("MAD", "BOG"): {
                "hours": [12],
                "duration": 10,
            },
            ("EZE", "MAD"): {
                "hours": [1],
                "duration": 11.5,
            },
            ("MAD", "EZE"): {
                "hours": [23],
                "duration": 11.5,
            },
            ("CLO", "MDE"): {
                "hours": [6, 8, 10, 12, 14, 16, 18, 20],
                "duration": 1,
            },
            ("MDE", "CLO"): {
                "hours": [7, 9, 11, 13, 15, 17, 19, 21],
                "duration": 1,
            },
            ("CLO", "CTG"): {
                "hours": [7, 11, 15, 19],
                "duration": 1.25,
            },
            ("CTG", "CLO"): {
                "hours": [6, 10, 14, 18],
                "duration": 1.25,
            },
            ("MDE", "EZE"): {
                "hours": [22],
                "duration": 6.5,
            },
            ("EZE", "MDE"): {
                "hours": [2],
                "duration": 6.5,
            },
            ("BOG", "EZE"): {
                "hours": [14, 21],
                "duration": 6.5,
            },
            ("EZE", "BOG"): {
                "hours": [2, 11],
                "duration": 6.5,
            },
        }

        for day in range(days):
            base_date = start_date + timedelta(days=day)

            for (origin, dest), config in routes.items():
                for hour in config["hours"]:
                    departure = make_aware(
                        datetime.combine(
                            base_date.date(),
                            time(hour, 0),
                        )
                    ) + timedelta(minutes=random.randint(-10, 10))

                    arrival = departure + timedelta(hours=config["duration"]) + timedelta(minutes=random.randint(-10, 10))

                    Journey.objects.get_or_create(
                        origin=origin,
                        destination=dest,
                        flight_number=f"XX{random.randint(1000, 9999)}",
                        departure_time=departure,
                        arrival_time=arrival,
                    )

