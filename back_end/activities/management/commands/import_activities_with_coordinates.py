import json
import os
from django.core.management.base import BaseCommand
from activities.models import Activity

class Command(BaseCommand):
    help = 'Import activities from data_with_coordinates.json'

    def handle(self, *args, **options):
        # Get the path to data_with_coordinates.json (it's in the back_end directory)
        data_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), 'data_with_coordinates.json')
        
        try:
            with open(data_file, 'r', encoding='utf-8') as f:
                activities_data = json.load(f)
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f"Could not find data_with_coordinates.json at {data_file}"))
            return
        except json.JSONDecodeError as e:
            self.stdout.write(self.style.ERROR(f"Invalid JSON in data_with_coordinates.json: {e}"))
            return

        # Clear existing activities
        Activity.objects.all().delete()
        
        imported_count = 0
        
        for activity_data in activities_data:
            try:
                # Clean the title by removing the number prefix
                title = activity_data.get('title', '').strip()
                if title and title[0].isdigit():
                    # Remove the number prefix (e.g., "1. " from "1. Activity Name")
                    title = '. '.join(title.split('. ')[1:]) if '. ' in title else title
                
                # Parse rating
                rating = None
                if activity_data.get('rating'):
                    try:
                        rating = float(activity_data['rating'])
                    except (ValueError, TypeError):
                        rating = None
                
                # Parse coordinates
                latitude = None
                longitude = None
                if activity_data.get('latitude'):
                    try:
                        latitude = float(activity_data['latitude'])
                    except (ValueError, TypeError):
                        latitude = None
                        
                if activity_data.get('longitude'):
                    try:
                        longitude = float(activity_data['longitude'])
                    except (ValueError, TypeError):
                        longitude = None
                
                # Use the highlight field directly from JSON data
                highlights = activity_data.get('highlight', '')
                
                Activity.objects.create(
                    title=title,
                    href=activity_data.get('href', ''),
                    rating=rating,
                    reviews=activity_data.get('reviews'),
                    activity_type=activity_data.get('type', ''),
                    open_status=activity_data.get('openStatus'),
                    review_text=activity_data.get('reviewText'),
                    img=activity_data.get('img'),
                    location=activity_data.get('location', ''),
                    latitude=latitude,
                    longitude=longitude,
                    price=activity_data.get('price', ''),
                    highlights=highlights
                )
                imported_count += 1
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error importing activity: {e}"))
                self.stdout.write(self.style.ERROR(f"Activity data: {activity_data}"))
                continue

        self.stdout.write(self.style.SUCCESS(f'Successfully imported {imported_count} activities with coordinates'))