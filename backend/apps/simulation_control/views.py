from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from backend.services.live_simulation import get_current_state, update_house, update_weather

class ControlStateView(APIView):
    """
    GET /api/simulation/control/state/
    Returns full simulation engine live state including houses and weather.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # reuse get_current_state which returns list of house data
        # Use all_houses=True to allow viewing all houses in control panel
        houses_data = get_current_state(request.user, all_houses=True)
        
        # We also want global weather state. 
        # get_current_state returns house data which includes weather, 
        # but we can grab it from flight to be explicit or just take from first house.
        weather_data = {}
        if houses_data:
            # All houses share same weather in this single-node sim
            first = houses_data[0]
            weather_data = {
                'solar_radiation': first.get('solar_radiation'),
                'temperature': first.get('temperature'),
                'cloud_coverage': first.get('cloud_coverage'),
                # We might want to know if it's overridden. 
                # The current get_current_state doesn't explicitly modify return to say "is_overridden"
                # but we can infer or add it to live_simulation if strictly needed.
                # For now, let's trust the values.
            }
            
        return Response({
            'houses': houses_data,
            'weather': weather_data
        })

class HouseUpdateView(APIView):
    """
    POST /api/simulation/control/update-house/
    Updates editable parameters for a specific house.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        house_id = request.data.get('house_id')
        if house_id is None:
            return Response({'error': 'house_id is required'}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            house_id = int(house_id)
        except (ValueError, TypeError):
            return Response({'error': 'house_id must be an integer'}, status=status.HTTP_400_BAD_REQUEST)

        result = update_house(
            request.user,
            house_id,
            solar_capacity_kw=request.data.get('solar_capacity_kw'),
            base_load_kw=request.data.get('base_load_kw'),
            battery_capacity_kwh=request.data.get('battery_capacity_kwh')
        )
        
        if result is None:
             return Response(
                {'error': 'House not found or not editable.'}, 
                status=status.HTTP_404_NOT_FOUND
            )
            
        return Response(result)

class WeatherUpdateView(APIView):
    """
    POST /api/simulation/control/update-weather/
    Overrides manual weather parameters.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        # Extract params
        solar = request.data.get('solar_radiation')
        temp = request.data.get('temperature')
        cloud = request.data.get('cloud_coverage')
        
        # Call service
        new_weather = update_weather(
            solar_radiation=solar,
            temperature=temp,
            cloud_coverage=cloud
        )
        
        return Response(new_weather)
