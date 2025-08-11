import json
import os
from django.core.management.base import BaseCommand
from activities.models import Activity

class Command(BaseCommand):
    help = 'Import activities with coordinates and highlights from JSON file'

    def handle(self, *args, **options):
        # Clear existing activities
        Activity.objects.all().delete()
        self.stdout.write(self.style.SUCCESS('Cleared existing activities'))
        
        # Get the path to the JSON file
        json_file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '..', 'data_with_coordinates_and_highlights.json')
        
        try:
            with open(json_file_path, 'r', encoding='utf-8') as file:
                activities_data = json.load(file)
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'File not found: {json_file_path}'))
            return
        except json.JSONDecodeError as e:
            self.stdout.write(self.style.ERROR(f'Error decoding JSON: {e}'))
            return
        
        imported_count = 0
        
        for activity_data in activities_data:
            try:
                # Extract data from JSON
                title = activity_data.get('title', '')
                href = activity_data.get('href', '')
                rating = activity_data.get('rating')
                reviews = activity_data.get('reviews', '')
                activity_type = activity_data.get('type', '')
                open_status = activity_data.get('openStatus')
                review_text = activity_data.get('reviewText')
                img = activity_data.get('img')
                location = activity_data.get('location', '')
                price = activity_data.get('price', '')
                latitude = activity_data.get('latitude')
                longitude = activity_data.get('longitude')
                highlights = activity_data.get('highlight', '')
                
                # Convert rating to decimal if it exists
                if rating:
                    try:
                        rating = float(rating)
                    except (ValueError, TypeError):
                        rating = None
                
                # Convert coordinates to decimal if they exist
                if latitude:
                    try:
                        latitude = float(latitude)
                    except (ValueError, TypeError):
                        latitude = None
                        
                if longitude:
                    try:
                        longitude = float(longitude)
                    except (ValueError, TypeError):
                        longitude = None
                
                # Create Activity object
                activity = Activity.objects.create(
                    title=title,
                    href=href,
                    rating=rating,
                    reviews=reviews,
                    activity_type=activity_type,
                    open_status=open_status,
                    review_text=review_text,
                    img=img,
                    location=location,
                    price=price,
                    latitude=latitude,
                    longitude=longitude,
                    highlights=highlights
                )
                
                imported_count += 1
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error importing activity {activity_data.get("title", "Unknown")}: {e}'))
                continue
        
        self.stdout.write(self.style.SUCCESS(f'Successfully imported {imported_count} activities with coordinates and highlights'))