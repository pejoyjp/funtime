import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from activities.models import Activity

activities_with_highlights = Activity.objects.filter(highlights__isnull=False).exclude(highlights='')
print(f'Activities with highlights: {activities_with_highlights.count()}')

for activity in activities_with_highlights[:3]:
    print(f'ID: {activity.id}, Title: {activity.title}')
    print(f'Highlights: {activity.highlights[:200]}...')
    print('---')