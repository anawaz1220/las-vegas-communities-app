// Initialize the map centered on Las Vegas
const map = L.map('map', {
    zoomControl: false  // We'll add it manually to bottom left
}).setView([36.1699, -115.1398], 10);

// Add zoom control to bottom left
L.control.zoom({
    position: 'bottomleft'
}).addTo(map);

// Add light gray minimal basemap (CartoDB Positron)
L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
    subdomains: 'abcd',
    maxZoom: 20
}).addTo(map);

// Color palette for different communities
const colors = [
    '#667eea', '#764ba2', '#f093fb', '#4facfe',
    '#43e97b', '#fa709a', '#fee140', '#30cfd0',
    '#a8edea', '#fed6e3', '#c471f5', '#fa71cd'
];

let colorIndex = 0;

/**
 * Get a color for a community (cycles through the color palette)
 */
function getColor() {
    const color = colors[colorIndex % colors.length];
    colorIndex++;
    return color;
}

/**
 * Open drawer with community details
 */
function openDrawer(properties) {
    const drawer = document.getElementById('drawer');
    const drawerTitle = document.getElementById('drawerTitle');
    const drawerBody = document.getElementById('drawerBody');

    // Set title (only pdf_name)
    drawerTitle.textContent = properties.pdf_name || 'Unknown Community';

    // Build drawer body content
    let bodyHTML = '';

    if (properties.city_master_plan) {
        bodyHTML += `
            <div class="drawer-field">
                <div class="field-label">City Master Plan</div>
                <div class="field-value">${properties.city_master_plan}</div>
            </div>
        `;
    }

    if (properties.type) {
        bodyHTML += `
            <div class="drawer-field">
                <div class="field-label">Type</div>
                <div class="field-value">${properties.type}</div>
            </div>
        `;
    }

    if (properties.approx_homes) {
        bodyHTML += `
            <div class="drawer-field">
                <div class="field-label">Approximate Homes</div>
                <div class="field-value">${properties.approx_homes}</div>
            </div>
        `;
    }

    if (properties.hoa) {
        bodyHTML += `
            <div class="drawer-field">
                <div class="field-label">HOA</div>
                <div class="field-value">${properties.hoa}</div>
            </div>
        `;
    }

    if (properties.notes) {
        bodyHTML += `
            <div class="drawer-field">
                <div class="field-label">Notes</div>
                <div class="field-value">${properties.notes}</div>
            </div>
        `;
    }

    drawerBody.innerHTML = bodyHTML;
    drawer.classList.add('open');
}

/**
 * Close drawer
 */
function closeDrawer() {
    const drawer = document.getElementById('drawer');
    drawer.classList.remove('open');
}

/**
 * Style function for GeoJSON features
 */
function styleFeature(feature) {
    const color = getColor();
    return {
        color: color,
        weight: 2,
        opacity: 1,
        fillColor: color,
        fillOpacity: 0.3,
        className: 'matched-polygon'
    };
}

// Store currently selected layer
let selectedLayer = null;

/**
 * Handle feature interactions
 */
function onEachFeature(feature, layer) {
    const props = feature.properties;

    // Store layer reference for search functionality
    layer.feature.layer = layer;

    // Add hover effect
    layer.on({
        mouseover: function(e) {
            const layer = e.target;
            if (layer !== selectedLayer) {
                layer.setStyle({
                    weight: 3,
                    fillOpacity: 0.5
                });
            }
        },
        mouseout: function(e) {
            const layer = e.target;
            if (layer !== selectedLayer) {
                layer.setStyle({
                    weight: 2,
                    fillOpacity: 0.3
                });
            }
        },
        click: function(e) {
            const layer = e.target;
            const bounds = layer.getBounds();
            const center = bounds.getCenter();

            // Reset previous selection
            if (selectedLayer) {
                geoJsonLayer.resetStyle(selectedLayer);
            }

            // Highlight selected layer
            selectedLayer = layer;
            layer.setStyle({
                weight: 4,
                fillOpacity: 0.6,
                color: '#ff6b6b'
            });

            // Zoom to feature
            map.flyTo(center, 15, {
                duration: 1.5
            });

            // Open drawer
            openDrawer(props);
        }
    });
}

// Store all communities and layers for search
let allCommunities = [];
let geoJsonLayer = null;

/**
 * Load and render GeoJSON data
 */
fetch('final_communities.geojson')
    .then(response => response.json())
    .then(data => {
        // Filter only matched communities
        const matchedFeatures = data.features.filter(feature =>
            feature.properties.status === 'matched'
        );

        // Create a new GeoJSON object with only matched features
        const matchedGeoJSON = {
            type: 'FeatureCollection',
            features: matchedFeatures
        };

        // Add GeoJSON layer to map
        geoJsonLayer = L.geoJSON(matchedGeoJSON, {
            style: styleFeature,
            onEachFeature: onEachFeature
        }).addTo(map);

        // Store communities for search
        allCommunities = matchedFeatures;

        // Fit map bounds to show all communities
        if (matchedFeatures.length > 0) {
            map.fitBounds(geoJsonLayer.getBounds(), {
                padding: [30, 30]
            });
        }

        console.log(`Loaded ${matchedFeatures.length} matched communities`);

        // Initialize search functionality
        initializeSearch();
    })
    .catch(error => {
        console.error('Error loading GeoJSON:', error);
        alert('Error loading community data. Please check the console for details.');
    });

/**
 * Initialize search functionality
 */
function initializeSearch() {
    const searchToggle = document.getElementById('searchToggle');
    const searchInputWrapper = document.querySelector('.search-input-wrapper');
    const searchInput = document.getElementById('searchInput');
    const searchDropdown = document.getElementById('searchDropdown');
    const drawerCloseBtn = document.getElementById('drawerClose');

    // Toggle search input visibility
    searchToggle.addEventListener('click', (e) => {
        e.stopPropagation();
        const isActive = searchInputWrapper.classList.toggle('active');
        if (isActive) {
            // Update dropdown first, then show it
            updateSearchDropdown('');
            searchDropdown.classList.add('active');
            setTimeout(() => {
                searchInput.focus();
            }, 300);
        } else {
            searchDropdown.classList.remove('active');
            searchInput.value = '';
        }
    });

    // Show dropdown on focus
    searchInput.addEventListener('focus', () => {
        updateSearchDropdown(searchInput.value || '');
        searchDropdown.classList.add('active');
    });

    // Filter as user types
    searchInput.addEventListener('input', (e) => {
        const query = e.target.value;
        updateSearchDropdown(query);
        searchDropdown.classList.add('active');
    });

    // Close dropdown when clicking outside
    document.addEventListener('click', (e) => {
        if (!e.target.closest('.search-container')) {
            searchDropdown.classList.remove('active');
            searchInputWrapper.classList.remove('active');
            searchInput.value = '';
        }
    });

    // Close drawer button
    drawerCloseBtn.addEventListener('click', () => {
        closeDrawer();
        // Reset selected layer highlight
        if (selectedLayer) {
            geoJsonLayer.resetStyle(selectedLayer);
            selectedLayer = null;
        }
    });
}

/**
 * Update search dropdown based on query
 */
function updateSearchDropdown(query) {
    const searchDropdown = document.getElementById('searchDropdown');
    const lowerQuery = query.toLowerCase();

    // Filter communities
    const filtered = allCommunities.filter(feature => {
        const name = (feature.properties.pdf_name || '').toLowerCase();
        return name.includes(lowerQuery);
    });

    // Sort by name
    filtered.sort((a, b) => {
        const nameA = a.properties.pdf_name || '';
        const nameB = b.properties.pdf_name || '';
        return nameA.localeCompare(nameB);
    });

    // Build dropdown HTML
    let html = '';
    filtered.forEach(feature => {
        const props = feature.properties;
        html += `
            <div class="search-dropdown-item" data-feature-id="${allCommunities.indexOf(feature)}">
                <div class="search-dropdown-item-name">${props.pdf_name || 'Unknown'}</div>
                <div class="search-dropdown-item-subtitle">${props.city_master_plan || 'N/A'}</div>
            </div>
        `;
    });

    if (html === '') {
        html = '<div class="search-dropdown-item"><div class="search-dropdown-item-name">No results found</div></div>';
    }

    searchDropdown.innerHTML = html;

    // Add click handlers to dropdown items
    searchDropdown.querySelectorAll('.search-dropdown-item[data-feature-id]').forEach(item => {
        item.addEventListener('click', () => {
            const featureId = parseInt(item.getAttribute('data-feature-id'));
            const feature = allCommunities[featureId];
            flyToCommunity(feature);
        });
    });
}

/**
 * Fly to community and open drawer
 */
function flyToCommunity(feature) {
    const searchDropdown = document.getElementById('searchDropdown');
    const searchInputWrapper = document.querySelector('.search-input-wrapper');
    const searchInput = document.getElementById('searchInput');

    // Get center of the polygon
    const layer = geoJsonLayer.getLayers().find(l =>
        l.feature.properties.pdf_name === feature.properties.pdf_name
    );

    if (layer) {
        const bounds = layer.getBounds();
        const center = bounds.getCenter();

        // Reset previous selection
        if (selectedLayer) {
            geoJsonLayer.resetStyle(selectedLayer);
        }

        // Highlight selected layer
        selectedLayer = layer;
        layer.setStyle({
            weight: 4,
            fillOpacity: 0.6,
            color: '#ff6b6b'
        });

        // Fly to location at zoom level 15
        map.flyTo(center, 15, {
            duration: 1.5
        });

        // Open drawer with community details
        openDrawer(feature.properties);
    }

    // Close search
    searchDropdown.classList.remove('active');
    searchInputWrapper.classList.remove('active');
    searchInput.value = '';
}
