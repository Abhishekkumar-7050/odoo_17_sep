/** @odoo-module **/

import { Component, useState, onMounted } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";


export class ClientMap extends Component {
    setup() {
        this.orm = useService("orm");
        this.state = useState({
            selectedClient: null,
        });
        onMounted(() => this.initMap());
    }

    async initMap() {
        const mapContainer = document.getElementById("client-map");
        if (!mapContainer) {
            console.error("Map container not found!");
            return;
        }

        if (typeof L === "undefined") {
            console.error("Leaflet is not loaded!");
            return;
        }

        this.map = L.map("client-map").setView([20.5937, 78.9629], 5);
        L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png").addTo(this.map);

        this.markers = {};
        this.listEl = document.getElementById("client-names");

        const toggle = document.getElementById("toggle-client-list");
        const sidebar = document.getElementById("client-list");
        toggle.addEventListener("click", () => {
            const hidden = sidebar.style.width === "0px";
            sidebar.style.width = hidden ? "280px" : "0px";
            toggle.textContent = hidden ? "▼" : "▶";
            setTimeout(() => this.map && this.map.invalidateSize(), 300);
        });

        await this.loadClients();
    }

    async loadClients() {
            this.allClients = await this.orm.call("res.partner", "get_partner_locations", [], {});
            if (!this.allClients.length) return;

            this.clearMarkers();
            this.allClients.forEach(client => this.addMarker(client));
            this.renderClientList();
        }
        
    clearMarkers() {
        Object.values(this.markers).forEach(marker => this.map.removeLayer(marker));
        this.markers = {};
    }

    addMarker(client) {
        const marker = L.marker([client.lat, client.lng])
            .addTo(this.map)
            .bindPopup(`
                <div style="font-family: sans-serif; font-size: 14px;">
                  <strong>${client.name}</strong><br/>
                  <div style="color: #555; margin: 4px 0;">${client.address || 'No address'}</div>
                  <button id="show-client-${client.id}"
                          style="margin-top: 4px; padding: 5px 8px; font-size: 13px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer;">
                    Show Only
                  </button>
                </div>
            `);

        this.markers[client.id] = marker;

        marker.on("popupopen", () => {
            setTimeout(() => {
                const btn = document.getElementById(`show-client-${client.id}`);
                if (btn) {
                    btn.addEventListener("click", () => this.showSingleClient(client));
                }
            }, 100);
        });
    }

    renderClientList() {
        this.listEl.innerHTML = "";
        this.allClients.forEach(client => {
            const li = document.createElement("li");
            li.textContent = client.name;
            Object.assign(li.style, {
                padding: "10px 15px",
                marginBottom: "10px",
                background: "#fff",
                cursor: "pointer",
                borderRadius: "6px",
                boxShadow: "0 1px 3px rgba(0,0,0,0.1)"
            });

            li.onmouseenter = () => li.style.background = "#e6f0ff";
            li.onmouseleave = () => li.style.background = "#fff";
            li.onclick = () => this.showSingleClient(client);

            this.listEl.appendChild(li);
        });
    }

    showSingleClient(client) {
            console.log("Clicked client:", client)
            this.state.selectedClient = client;
        }
        

    openClient() {
        const id = this.state.selectedClient.id;
        window.location.href = `/web#id=${id}&model=res.partner&view_type=form`;
    }

    navigateClient() {
        const { lat, lng } = this.state.selectedClient;
        const gmapsUrl = `https://www.google.com/maps/search/?api=1&query=${lat},${lng}`;
        window.open(gmapsUrl, "_blank");
    }
   

    async checkInClient() {
        console.log("Check In Clicked!");
        const client = this.state.selectedClient;
        if (!client) {
            alert("Please select a client before checking in!");
            return;
        }
    
        const today = new Date().toISOString().slice(0, 10);
        const gmapsUrl = `https://www.google.com/maps/search/?api=1&query=${client.lat},${client.lng}`;
    
        console.log("Client ID:", client.id);
        console.log("Date:", today);
        console.log("Google Maps URL:", gmapsUrl);
    
        await this.env.services.action.doAction({
            type: 'ir.actions.act_window',
            res_model: 'client.visit',
            view_mode: 'form',
            views: [[false, 'form']],
            target: 'current',
            context: {
                default_client_id: client.id,
                default_checkin_date: today,
                default_checkin_url: gmapsUrl,
               
            },
        });
    }

    async checkOutClient() {
        console.log("Check Out Clicked!");
        const client = this.state.selectedClient;
        if (!client) {
            alert("Please select a client before checking out!");
            return;
        }
    
        const today = new Date().toISOString().slice(0, 10);
        const gmapsUrl = `https://www.google.com/maps/search/?api=1&query=${client.lat},${client.lng}`;
    
        console.log("Client ID:", client.id);
        console.log("Date:", today);
        console.log("Google Maps URL:", gmapsUrl);
    
        await this.env.services.action.doAction({
            type: 'ir.actions.act_window',
            res_model: 'client.visit',
            view_mode: 'form',
            views: [[false, 'form']],
            target: 'current',
            context: {
                default_client_id: client.id,
                default_checkin_date: today,
                default_checkin_url: gmapsUrl,
                default_checkout_date: today,
                default_checkout_url: gmapsUrl,
                default_state: 'closed',
            },
        });
    }
    

    closePopup() {
        this.state.selectedClient = null;
        this.loadClients();
    }
}

ClientMap.template = "client_visits.client_map_template";
registry.category("actions").add("client_map_action", ClientMap);

