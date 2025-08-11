import requests
from django.conf import settings
from .models import Activity

class GeocodingService:
    """Service for geocoding addresses to coordinates"""
    
    def __init__(self):
        self.base_url = "https://nominatim.openstreetmap.org/search"
        
    def geocode_address(self, address):
        """
        Geocode an address to get latitude and longitude
        Using OpenStreetMap Nominatim API (free)
        """
        try:
            params = {
                'q': address,
                'format': 'json',
                'limit': 1,
                'addressdetails': 1
            }
            
            headers = {
                'User-Agent': 'FunTime App (contact@funtime.com)'
            }
            
            response = requests.get(self.base_url, params=params, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            
            if data:
                location = data[0]
                return {
                    'latitude': float(location['lat']),
                    'longitude': float(location['lon']),
                    'display_name': location.get('display_name', address)
                }
            return None
        except Exception as e:
            print(f"Geocoding error for '{address}': {e}")
            return None
    
    def geocode_activity(self, activity):
        """Geocode a single activity"""
        if activity.latitude and activity.longitude:
            return True  # Already has coordinates
        
        location_data = self.geocode_address(activity.location)
        if location_data:
            activity.latitude = location_data['latitude']
            activity.longitude = location_data['longitude']
            activity.save()
            return True
        return False
    
    def geocode_all_activities(self):
        """Geocode all activities that don't have coordinates"""
        activities = Activity.objects.filter(
            latitude__isnull=True,
            longitude__isnull=True
        )
        
        success_count = 0
        for activity in activities:
            if self.geocode_activity(activity):
                success_count += 1
                print(f"Geocoded: {activity.title}")
            else:
                print(f"Failed to geocode: {activity.title}")
        
        print(f"Successfully geocoded {success_count} out of {activities.count()} activities")
        return success_count

geocoding_service = GeocodingService()