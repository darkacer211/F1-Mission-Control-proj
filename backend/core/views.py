from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, FormParser
from .models import FlightLog
from .serializers import FlightLogSerializer
from .utils import analyze_flight_log
import os

class FlightLogViewSet(viewsets.ModelViewSet):
    queryset = FlightLog.objects.all().order_by('-uploaded_at')[:5]  # Keep last 5 accessible via list
    serializer_class = FlightLogSerializer
    parser_classes = (MultiPartParser, FormParser)

    def create(self, request, *args, **kwargs):
        file_serializer = FlightLogSerializer(data=request.data)
        if file_serializer.is_valid():
            flight_log = file_serializer.save()
            flight_log.filename = flight_log.file.name
            
            # Perform Analysis
            try:
                stats, chart_data = analyze_flight_log(flight_log.file.path)
                
                if stats is None: # Error case
                     flight_log.delete()
                     return Response({'error': chart_data}, status=status.HTTP_400_BAD_REQUEST)

                # Update Model
                flight_log.stability_score = stats['stability_score']
                flight_log.is_critical = stats['is_critical']
                flight_log.is_unstable = stats['is_unstable']
                flight_log.anomalies = stats['anomalies']
                flight_log.save()
                
                # Update serializer data with new fields
                response_data = FlightLogSerializer(flight_log).data
                response_data['chart_data'] = chart_data
                response_data['stats'] = stats
                
                return Response(response_data, status=status.HTTP_201_CREATED)

            except Exception as e:
                flight_log.delete()
                return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return Response(file_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        flight_log = self.get_object()
        # Re-run analysis or stored? 
        # We stored summary in DB, but chart data is heavy. 
        # Let's re-parse for the full chart data if requested specifically, 
        # or we could have stored it. For now, re-parsing is safer for storage size.
        stats, chart_data = analyze_flight_log(flight_log.file.path)
        
        response_data = FlightLogSerializer(flight_log).data
        response_data['chart_data'] = chart_data
        response_data['stats'] = stats
        return Response(response_data)
