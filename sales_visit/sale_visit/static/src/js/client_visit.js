/** @odoo-module **/

import { Component, useState, onMounted, useRef, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class ClientDashboard extends Component {
    setup() {
        this.orm = useService('orm');
        this.action = useService('action');
        this.notification = useService('notification');
        this.http = useService("http");

        this.state = useState({
            compliantClients: [],
            otherClients: [],
            selectedClient: null,
            openVisitId: null,
            isLoading: true,
        });
        
        this.mapContainer = useRef("map");
        this.map = null; 
        this.marker = null;
        this.infoWindow = null;

        onMounted(() => {
            this.initMap();
            // this._fetchClients();
            this.loadAndProcessClients()
        });
    }

    initMap() {
        if (!this.mapContainer.el) { return; }
        this.map = new google.maps.Map(this.mapContainer.el, {
            center: { lat: 26.9124, lng: 75.7873 },
            zoom: 5,
        });
        this.infoWindow = new google.maps.InfoWindow();
    }

    async _fetchClients() {
        try {
            this.state.clients = await this.orm.searchRead('res.partner',
                [['partner_latitude', '!=', false], ['partner_longitude', '!=', false]],
                ['display_name', 'partner_latitude', 'partner_longitude']
            );
        } catch (error) {
            console.error("No one client Found !", error);
        }
    }
    //  fetch filtered   partners
    async loadAndProcessClients() {
        this.state.isLoading = true;
        try {
            const maxDistance = await this.http.post("/sale_visit/get_max_distance", {});

            console.log("max distance",maxDistance );
            
            navigator.geolocation.getCurrentPosition(async (position) => {
                // ## SUCCESS CASE (Jab location mil jaye) ##
                const { latitude, longitude } = position.coords;
                const userLoc = { lat: latitude, lon: longitude };

                const domain = [
                    ['partner_latitude', '!=', false],
                    ['partner_longitude', '!=', false],
                    ['need_visit', '=', true]
                ];
                const clients = await this.orm.searchRead('res.partner', domain,
                    ['display_name', 'partner_latitude', 'partner_longitude']
                );
                console.log(" client" , clients);
                

                const compliant = [];
                const others = [];
                clients.forEach(client => {
                    const clientLoc = { lat: client.partner_latitude, lon: client.partner_longitude };
                    const distance = this.calculateDistance(userLoc, clientLoc);
                    client.distance = distance;

                    if (distance <= maxDistance) {
                        compliant.push(client);
                    } else {
                        others.push(client);
                    }
                });
                
                this.state.compliantClients = compliant;
                this.state.otherClients = others;
                this.state.isLoading = false;

            }, async (error) => {
                // ## FALLBACK CASE (Jab location na mile) ##
                this.notification.add("Could not get your location. Displaying all clients without distance sorting.", { type: "warning" });
                
                // Yahan hum fallback logic ko direct daal denge
                const domain = [['partner_latitude', '!=', false], ['partner_longitude', '!=', false], ['need_visit', '=', true]];
                this.state.otherClients = await this.orm.searchRead('res.partner', domain, ['display_name', 'partner_latitude', 'partner_longitude']);
                this.state.compliantClients = []; // Compliant list ko khaali rakhein
                
                this.state.isLoading = false;
            });

        } catch (error) {
            console.error("Error loading data:", error);
            this.state.isLoading = false;
        }
    }
    
    calculateDistance(loc1, loc2) {
        const R = 6371;
        const dLat = (loc2.lat - loc1.lat) * Math.PI / 180;
        const dLon = (loc2.lon - loc1.lon) * Math.PI / 180;
        const a = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
                  Math.cos(loc1.lat * Math.PI / 180) * Math.cos(loc2.lat * Math.PI / 180) *
                  Math.sin(dLon / 2) * Math.sin(dLon / 2);
        const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
        return R * c;
    }




    // ## UPDATED: selectClient ab open visit check karega
    async selectClient(client) {
        if (!client || !client.partner_latitude || !client.partner_longitude) { return; }
        this.state.selectedClient = client;

        // Backend se check karo ki is client ke liye koi open visit hai ya nahi
        const openVisitId = await this.orm.call("sales.visit", "get_open_visit_for_customer", [client.id]);
        this.state.openVisitId = openVisitId;
        
        this._updateMap();
    }

    // ## UPDATED: _updateMap ab condition ke hisab se button dikhayega
    _updateMap() {
        const { selectedClient, openVisitId } = this.state;
        if (!this.map || !selectedClient) { return; }

        const position = { 
            lat: Number(selectedClient.partner_latitude), 
            lng: Number(selectedClient.partner_longitude) 
        };

        this.map.setCenter(position);
        this.map.setZoom(15);

        if (!this.marker) {
            this.marker = new google.maps.Marker({ map: this.map });
            this.marker.addListener('click', () => this.infoWindow.open(this.map, this.marker));
        }
        this.marker.setPosition(position);
        this.marker.setTitle(selectedClient.display_name);

        let contentString = '';
        if (openVisitId) {
            // Agar open visit hai, to "Check Out" button dikhao
            contentString = `
                <div>
                    <h5>${selectedClient.display_name}</h5>
                    <p class="text-muted">Visit is ongoing.</p>
                    <button id="checkout-btn" class="btn btn-danger btn-sm">
                        <i class="fa fa-sign-out me-1"/> Check Out
                    </button>
                </div>
            `;
        } else {
            // Agar open visit nahi hai, to "Check-in" button dikhao
            contentString = `
                <div>
                    <h5>${selectedClient.display_name}</h5>
                    <button id="checkin-btn" class="btn btn-primary btn-sm">
                        <i class="fa fa-map-marker me-1"/> Check-in
                    </button>
                </div>
            `;
        }
        this.infoWindow.setContent(contentString);
    
        google.maps.event.addListener(this.infoWindow, 'domready', () => {
            if (openVisitId) {
                document.getElementById('checkout-btn')?.addEventListener('click', () => {
                    this.performCheckOut(openVisitId);
                });
            } else {
                document.getElementById('checkin-btn')?.addEventListener('click', () => {
                    this.performCheckIn(selectedClient.id);
                });
            }
        });

        this.infoWindow.open(this.map, this.marker);
    }

     async performCheckIn(clientId) {
        this.notification.add("Fetching the  location", { type: "info" });
        this.infoWindow.close(); // Popup ko band kar dein

        navigator.geolocation.getCurrentPosition(
            async (position) => {
                const { latitude, longitude } = position.coords;
                try {

                    // Python method ko call karein
                
                    const resultAction = await this.orm.call("sales.visit", "create_check_in", [clientId, latitude, longitude]);
                    this.notification.add("Check-in sucess!", { type: "success" });
                    console.log(resultAction);
                    
                    this.action.doAction(resultAction);
                } catch (error) {
                    this.notification.add("Check-in  failed.", { type: "danger" });
                    console.error("Check-in failed:", error);
                }
            },
            (error) => {
                this.notification.add("Your location  not  found !", { type: "danger" });
                console.error("Geolocation error:", error);
            }
        )
        }

    // ## NEW: Check-out process ko handle karne ke liye naya function
    async performCheckOut(visitId) {
        this.notification.add("Fetching location for checkout...", { type: "info" });
        this.infoWindow.close();

        navigator.geolocation.getCurrentPosition(
            async (position) => {
                const { latitude, longitude } = position.coords;
                try {
                    await this.orm.call("sales.visit", "action_check_out", [[visitId], latitude, longitude]);
                    this.notification.add("Check-out successful!", { type: "success" });
                    
                    // State update karein aur map ko refresh karein
                    this.state.openVisitId = null;
                    this._updateMap(); // Taaki button wapas "Check-in" ho jaye
                } catch (error) {
                    this.notification.add(`Check-out failed: ${error.message?.data?.message || error.message}`, { type: "danger" });
                    console.error("Check-out failed:", error);
                }
            },
            (error) => {
                this.notification.add("Your location could not be found!", { type: "danger" });
                console.error("Geolocation error:", error);
            }
        );
    }
}

ClientDashboard.template = "sale_visit.ClientDashboard";
registry.category("actions").add("client_visit_map_tag", ClientDashboard);
