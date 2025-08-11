from django.core.management.base import BaseCommand
from activities.geocoding_service import geocoding_service

class Command(BaseCommand):
    help = 'Geocode activities to add latitude and longitude coordinates'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting geocoding process...'))
        
        success_count = geocoding_service.geocode_all_activities()
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully geocoded {success_count} activities!')
        )