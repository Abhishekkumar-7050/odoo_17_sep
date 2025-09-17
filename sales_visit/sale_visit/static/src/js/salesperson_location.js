// /** @odoo-module **/

import { Component, useState, onMounted, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class SalespersonDashboard extends Component {
    setup() {
        this.orm = useService('orm');
        this.state = useState({
            salespeople: [],
            selectedUser: null,
            // Latitude and longitude are part of selectedUser, so not strictly needed here
            // but we can keep them for clarity if you prefer.
            latitude: null,
            longitude: null,
        });
        
        // This holds the reference to the DOM element with t-ref="map"
        this.mapContainer = useRef("map");

        // This will hold the Google Map instance
        this.map = null; 
        
        // This will hold the single marker instance
        this.marker = null;

        // Fetch salesperson data immediately
        this._fetchSalespeople();

        // **CORRECTION 1: Moved map loading and initialization to onMounted**
        onMounted(() => {
            // this.loadGoogleMaps()
            //     .then(() => this.initMap())
            //     .catch((error) => console.error("Google Maps failed to load", error));
            this.initMap()
        });
    }

    // Load the Google Maps API script
    loadGoogleMaps() {
        return new Promise((resolve, reject) => {
            if (window.google && window.google.maps) {
                resolve();
                return;
            }
            const script = document.createElement('script');
            // IMPORTANT: Replace with your actual API key.
            // It's better practice to store this in Odoo's system parameters.
            script.src = "https://maps.googleapis.com/maps/api/js?key=YOUR_API_KEY_HERE";
            script.async = true;
            script.defer = true;
            script.onload = () => resolve();
            script.onerror = (err) => reject(err);
            document.head.appendChild(script);
        });
    }

    // Initialize the Google Map
    async initMap() {
        // **CORRECTION 2: Check for the .el property of the ref**
        if (!this.mapContainer.el) {
            console.error("Google Maps container not found!");
            return;
        }

        // Initialize map at a default location (India)
        this.map = new google.maps.Map(this.mapContainer.el, { // <-- Use .el to get the DOM element
            center: { lat: 20.5937, lng: 78.9629 },
            zoom: 5,
        });
    }

    // Fetch all salespeople data
    async _fetchSalespeople() {
        try {
            const result = await this.orm.searchRead(
                'res.users',
                [['live_latitude', '!=', false], ['live_longitude', '!=', false]], // Optional: Filter for users with location
                ['name', 'live_latitude', 'live_longitude']
            );
            this.state.salespeople = result;
        } catch (error) {
            console.error("Failed to fetch salespeople:", error);
        }
    }

    // Handle selecting a salesperson from the sidebar
    selectUser = (user) =>{
        if (!user || user.live_latitude === false || user.live_longitude === false) {
            console.warn("Selected user has no location data.", user);
            return;
        }
        
        this.state.selectedUser = user;
        this.state.latitude = user.live_latitude;
        this.state.longitude = user.live_longitude;

        this._updateMap();
    }

    _updateMap() {
        const { latitude, longitude } = this.state;
        if (!this.map || latitude == null || longitude == null) {
            console.error("Map not ready or location data missing.");
            return;
        }

        const position = { lat: Number(latitude), lng: Number(longitude) };

        // Center the map on the new position
        this.map.setCenter(position);
        this.map.setZoom(15); // Zoom in for a better view

        // **CORRECTION 3: Better marker management**
        if (this.marker) {
            // If marker already exists, just update its position
            this.marker.setPosition(position);
        } else {
            // Otherwise, create a new marker and store it
            this.marker = new google.maps.Marker({
                position,
                map: this.map,
                title: this.state.selectedUser.name,
            });
        }
    }
}

SalespersonDashboard.template = "sale_visit.SalespersonDashboard";
registry.category("actions").add("salesperson_map_tag", SalespersonDashboard);

