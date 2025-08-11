<template>
  <div class="map-container">
    <div class="map-header">
      <h3>{{ title }}</h3>
      <a-button v-if="showFullscreenBtn" @click="toggleFullscreen" type="text" size="small">
        <template #icon>
          <icon-fullscreen v-if="!isFullscreen" />
          <icon-fullscreen-exit v-else />
        </template>
        {{ isFullscreen ? 'Exit Fullscreen' : 'Fullscreen' }}
      </a-button>
    </div>
    
    <div 
      ref="mapContainer" 
      class="map-wrapper"
      :class="{ 'fullscreen': isFullscreen }"
    >
      <div v-if="loading" class="map-loading">
        <a-spin size="large" />
        <p>Loading map...</p>
      </div>
      
      <div v-else-if="!hasValidCoordinates" class="map-placeholder">
        <icon-location />
        <p>Searching for location...</p>
        <p class="location-text">{{ locationText }}</p>
        <p style="font-size: 12px; color: #86909c; margin-top: 8px;">
          Trying to find coordinates for this address
        </p>
      </div>
      
      <div v-show="!loading && hasValidCoordinates" ref="mapElement" :id="mapId" class="map-element"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, watch, nextTick } from 'vue'
import { IconLocation, IconFullscreen, IconFullscreenExit } from '@arco-design/web-vue/es/icon'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

// Fix for default markers in Leaflet
delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
})

const props = defineProps({
  latitude: {
    type: [Number, String],
    default: null
  },
  longitude: {
    type: [Number, String], 
    default: null
  },
  title: {
    type: String,
    default: 'Location'
  },
  locationText: {
    type: String,
    default: ''
  },
  height: {
    type: String,
    default: '400px'
  },
  showFullscreenBtn: {
    type: Boolean,
    default: true
  },
  activities: {
    type: Array,
    default: () => []
  },
  centerOnActivity: {
    type: Object,
    default: null
  }
})

const mapContainer = ref(null)
const mapElement = ref(null)
const loading = ref(true)
const isFullscreen = ref(false)
const map = ref(null)
const markers = ref([])
const geocodedCoordinates = ref(null)

// Use a fixed ID instead of random to ensure consistency
const mapId = ref(`map-${Date.now()}-${Math.random().toString(36).substr(2, 6)}`)

const hasValidCoordinates = computed(() => {
  // Check individual coordinates first
  if (props.latitude && props.longitude) {
    return true
  }
  
  // Check if we have geocoded coordinates
  if (geocodedCoordinates.value) {
    return true
  }
  
  // Check activities array
  if (props.activities.length > 0) {
    return props.activities.some(activity => 
      activity.latitude && activity.longitude
    )
  }
  
  // Check if we have location text to geocode
  if (props.locationText && props.locationText.trim()) {
    return true
  }
  
  return false
})

// Geocoding function using Nominatim (OpenStreetMap)
const geocodeAddress = async (address) => {
  try {
    // First try: exact address with Cardiff context
    let searchAddress = `${address}, Cardiff, Wales, UK`
    let url = `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(searchAddress)}&limit=1`
    
    let response = await fetch(url)
    let data = await response.json()
    
    // If no results, try extracting area/suburb and searching for that
    if (!data || data.length === 0) {
      // Extract suburb/area from address (text after commas)
      const parts = address.split(',').map(part => part.trim())
      if (parts.length > 1) {
        // Try searching for the area/suburb
        const area = parts[1] || parts[0]
        searchAddress = `${area}, Cardiff, Wales`
        url = `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(searchAddress)}&limit=1`
        
        response = await fetch(url)
        data = await response.json()
      }
    }
    
    // If still no results, try just Cardiff postcode area
    if (!data || data.length === 0) {
      // Extract postcode if present
      const postcodeMatch = address.match(/CF\d+\s?\w*/i)
      if (postcodeMatch) {
        searchAddress = `${postcodeMatch[0]}, Cardiff, Wales`
        url = `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(searchAddress)}&limit=1`
        
        response = await fetch(url)
        data = await response.json()
      }
    }
    
    if (data && data.length > 0) {
      const result = data[0]
      console.log(`Geocoded "${address}" to:`, result.display_name)
      return {
        latitude: parseFloat(result.lat),
        longitude: parseFloat(result.lon)
      }
    }
    
    console.warn(`Could not geocode address: ${address}`)
    return null
  } catch (error) {
    console.error('Geocoding error:', error)
    return null
  }
}

const initMap = async () => {
  try {
    console.log('Starting map initialization...')
    console.log('mapElement.value:', mapElement.value)
    console.log('hasValidCoordinates:', hasValidCoordinates.value)
    
    // Try to geocode if we don't have coordinates but have location text
    if (!props.latitude && !props.longitude && props.locationText && !geocodedCoordinates.value) {
      console.log('Attempting to geocode address:', props.locationText)
      const coords = await geocodeAddress(props.locationText)
      if (coords) {
        geocodedCoordinates.value = coords
        console.log('Geocoded coordinates:', coords)
      }
    }

    if (!hasValidCoordinates.value) {
      console.log('No valid coordinates available')
      loading.value = false
      return
    }

    // Default center (Cardiff)
    let center = [51.4816, -3.1791]
    let zoom = 12

    // If we have a specific activity to center on
    if (props.centerOnActivity && props.centerOnActivity.latitude && props.centerOnActivity.longitude) {
      center = [parseFloat(props.centerOnActivity.latitude), parseFloat(props.centerOnActivity.longitude)]
      zoom = 15
      console.log('Using centerOnActivity coordinates:', center)
    }
    // If we have single coordinates
    else if (props.latitude && props.longitude) {
      center = [parseFloat(props.latitude), parseFloat(props.longitude)]
      zoom = 15
      console.log('Using prop coordinates:', center)
    }
    // If we have geocoded coordinates
    else if (geocodedCoordinates.value) {
      center = [geocodedCoordinates.value.latitude, geocodedCoordinates.value.longitude]
      zoom = 15
      console.log('Using geocoded coordinates:', center)
    }
    // If we have multiple activities, center on first valid one
    else if (props.activities.length > 0) {
      const firstActivity = props.activities.find(a => a.latitude && a.longitude)
      if (firstActivity) {
        center = [parseFloat(firstActivity.latitude), parseFloat(firstActivity.longitude)]
        zoom = 12
        console.log('Using first activity coordinates:', center)
      }
    }

    // Check if map element ref exists
    if (!mapElement.value) {
      console.error('Map element ref is null!')
      throw new Error('Map element ref not found')
    }
    
    console.log('Creating Leaflet map with center:', center, 'zoom:', zoom)
    
    // Clean up existing map if any
    if (map.value) {
      console.log('Removing existing map')
      map.value.remove()
      map.value = null
    }
    
    map.value = L.map(mapElement.value).setView(center, zoom)
    console.log('Leaflet map created successfully')

    // Add tile layer
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors'
    }).addTo(map.value)
    console.log('Tile layer added')

    // Add markers
    addMarkers()
    console.log('Markers added')
    
    loading.value = false
    console.log('Map initialization completed successfully')
  } catch (error) {
    console.error('Map initialization error:', error)
    console.error('Error stack:', error.stack)
    loading.value = false
  }
}

const addMarkers = () => {
  // Clear existing markers
  markers.value.forEach(marker => map.value.removeLayer(marker))
  markers.value = []

  // Add single activity marker (either from props or geocoded)
  let markerLat, markerLng
  if (props.latitude && props.longitude) {
    markerLat = parseFloat(props.latitude)
    markerLng = parseFloat(props.longitude)
  } else if (geocodedCoordinates.value) {
    markerLat = geocodedCoordinates.value.latitude
    markerLng = geocodedCoordinates.value.longitude
  }

  if (markerLat && markerLng) {
    const marker = L.marker([markerLat, markerLng])
      .addTo(map.value)
      .bindPopup(`
        <div class="marker-popup">
          <h4>${props.title}</h4>
          <p>${props.locationText}</p>
          ${geocodedCoordinates.value ? '<p><small>📍 Location found via geocoding</small></p>' : ''}
        </div>
      `)
    markers.value.push(marker)
  }

  // Add multiple activity markers
  if (props.activities.length > 0) {
    props.activities.forEach(activity => {
      if (activity.latitude && activity.longitude) {
        const marker = L.marker([parseFloat(activity.latitude), parseFloat(activity.longitude)])
          .addTo(map.value)
          .bindPopup(`
            <div class="marker-popup">
              <h4>${activity.title}</h4>
              <p><strong>Type:</strong> ${activity.activity_type}</p>
              <p><strong>Location:</strong> ${activity.location}</p>
              <p><strong>Price:</strong> ${activity.price}</p>
              ${activity.rating ? `<p><strong>Rating:</strong> ${activity.rating}/5</p>` : ''}
            </div>
          `)
        markers.value.push(marker)
      }
    })
  }
}

const toggleFullscreen = () => {
  isFullscreen.value = !isFullscreen.value
  
  setTimeout(() => {
    if (map.value) {
      map.value.invalidateSize()
    }
  }, 100)
}

// Watch for coordinate changes and reinitialize map
watch(() => [props.latitude, props.longitude, props.locationText], async () => {
  if (hasValidCoordinates.value && mapElement.value) {
    await nextTick()
    try {
      await initMap()
    } catch (error) {
      console.error('Map reinitialization error:', error)
    }
  }
}, { immediate: false })

watch(() => props.activities, () => {
  if (map.value) {
    addMarkers()
  }
}, { deep: true })

onMounted(async () => {
  console.log('ActivityMap mounted, props:', { latitude: props.latitude, longitude: props.longitude, location: props.locationText })
  
  // Wait for Vue to finish rendering
  await nextTick()
  
  // Initialize map after a short delay to ensure DOM is ready
  setTimeout(async () => {
    if (hasValidCoordinates.value) {
      console.log('Has valid coordinates, attempting to initialize map...')
      try {
        await initMap()
      } catch (error) {
        console.error('Map initialization failed:', error)
        loading.value = false
      }
    } else {
      console.log('No valid coordinates, showing placeholder')
      loading.value = false
    }
  }, 500)
})

onUnmounted(() => {
  if (map.value) {
    map.value.remove()
  }
})
</script>

<style scoped>
.map-container {
  border: 1px solid #e5e6eb;
  border-radius: 12px;
  overflow: hidden;
  background: white;
}

.map-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  background: #f7f8fa;
  border-bottom: 1px solid #e5e6eb;
}

.map-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #1d2129;
}

.map-wrapper {
  position: relative;
  height: v-bind(height);
  transition: all 0.3s ease;
}

.map-wrapper.fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  height: 100vh;
  z-index: 1000;
  background: white;
}

.map-element {
  width: 100%;
  height: 100%;
}

.map-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #86909c;
}

.map-loading p {
  margin-top: 12px;
  font-size: 14px;
}

.map-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #86909c;
  text-align: center;
  padding: 20px;
}

.map-placeholder .arco-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.map-placeholder p {
  margin: 4px 0;
  font-size: 14px;
}

.location-text {
  color: #4e5969;
  font-weight: 500;
}

/* Global styles for popup */
:global(.marker-popup) {
  min-width: 200px;
}

:global(.marker-popup h4) {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 600;
  color: #1d2129;
}

:global(.marker-popup p) {
  margin: 4px 0;
  font-size: 12px;
  color: #4e5969;
}

@media (max-width: 768px) {
  .map-header {
    padding: 12px 16px;
  }
  
  .map-wrapper {
    height: 300px;
  }
}
</style>