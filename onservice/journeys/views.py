from datetime import timedelta
from rest_framework import mixins
from rest_framework.decorators import action
from rest_framework.viewsets import GenericViewSet
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .serializers import JourneySearchSerializerList, JourneySerializer

from .models import Journey

MIN_CONNECTION_TIME = timedelta(hours=1)
MAX_CONNECTION_TIME = timedelta(hours=4)
MAX_JOURNEY_DURATION = timedelta(hours=24)

def get_duration(result):
    return (result["path"][-1]["arrival_time"] - result["path"][0]["departure_time"]).total_seconds()

class JourneyViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Journey.objects.all()
    serializer_class = JourneySerializer
    filterset_fields = {
        'origin': ['exact'],
        'destination' : ['exact'],
        'departure_time': ['date'],
        'arrival_time': ['date'],
        'flight_number': ['exact'],
    }
    authentication_classes = []
    permission_classes = []

    @action(detail=False, methods=['get'])
    def search(self, request):
        origin = request.query_params.get('origin')
        destination = request.query_params.get('destination')
        date = request.query_params.get('date')
        if not origin:
            raise ValidationError({'origin': 'This field is required'})
        if not destination:
            raise ValidationError({'destination': 'This field is required'})
        if not date:
            raise ValidationError({'date': 'This field is required'})
        
        response = []

        for item in Journey.objects.filter(
            origin=origin,
            destination=destination,
            departure_time__date=date,
        ):
            response.append({
                'connections': 1,
                'path': [
                    {
                        'flight_number': item.flight_number,
                        'origin': item.origin,
                        'destination': item.destination,
                        'departure_time': item.departure_time,
                        'arrival_time': item.arrival_time,
                    }
                ]
            })
        
        destinations_from_origin = Journey.objects.filter(
            origin=origin
        ).exclude(
            destination=destination
        ).values_list('destination', flat=True).distinct()
        connections = Journey.objects.filter(
            origin__in=destinations_from_origin,
            destination=destination,
        ).values_list('origin', flat=True).distinct()

        for connection in connections:
            first_leg = Journey.objects.filter(
                origin=origin,
                destination=connection,
                departure_time__date=date,
            )

            for flight in first_leg:
                second_leg = Journey.objects.filter(
                    origin=connection,
                    destination=destination,
                    departure_time__range=(flight.arrival_time + MIN_CONNECTION_TIME, flight.arrival_time + MAX_CONNECTION_TIME),
                    departure_time__lte=flight.departure_time + MAX_JOURNEY_DURATION,
                )

                for second_flight in second_leg:
                    response.append({
                        'connections': 2,
                        'path': [
                            {
                                'flight_number': flight.flight_number,
                                'origin': flight.origin,
                                'destination': flight.destination,
                                'departure_time': flight.departure_time,
                                'arrival_time': flight.arrival_time,
                            },
                            {
                                'flight_number': second_flight.flight_number,
                                'origin': second_flight.origin,
                                'destination': second_flight.destination,
                                'departure_time': second_flight.departure_time,
                                'arrival_time': second_flight.arrival_time,
                            }
                        ]
                    })
        serializer = JourneySearchSerializerList(data={'results': sorted(response, key=get_duration), 'count': len(response)})
        serializer.is_valid(raise_exception=True)
        return Response(data=serializer.validated_data, status=200)