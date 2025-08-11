import json

# Load data.json to get highlights
with open('data.json', 'r', encoding='utf-8') as f:
    data_with_highlights = json.load(f)

# Load data_with_coordinates.json
with open('data_with_coordinates.json', 'r', encoding='utf-8') as f:
    data_with_coordinates = json.load(f)

# Create a mapping of title to highlight
highlight_map = {}
for item in data_with_highlights:
    title = item.get('title', '')
    highlight = item.get('highlight', '')
    highlight_map[title] = highlight

# Add highlights to coordinates data
for item in data_with_coordinates:
    title = item.get('title', '')
    if title in highlight_map:
        item['highlight'] = highlight_map[title]
    else:
        item['highlight'] = ''

# Save the merged data
with open('data_with_coordinates_and_highlights.json', 'w', encoding='utf-8') as f:
    json.dump(data_with_coordinates, f, indent=2, ensure_ascii=False)

print(f"Merged {len(data_with_coordinates)} activities with highlights")
print(f"Activities with highlights: {sum(1 for item in data_with_coordinates if item.get('highlight', ''))}")