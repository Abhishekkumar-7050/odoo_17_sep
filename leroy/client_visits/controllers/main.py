from odoo import http
from odoo.http import request
import traceback
from datetime import date
import logging

_logger = logging.getLogger(__name__)

class ClientVisitMap(http.Controller):

    @http.route('/client_visits/live_map', type='http', auth='user', website=True)
    def show_live_map(self, **kwargs):
        uid = request.uid 
        return request.render('client_visits.live_location_map_template', {
            'uid': uid,
        })
    
    @http.route('/client_visits/get_tracked_users', type='json', auth='user')
    def get_tracked_users(self):
        users = request.env['res.users'].sudo().search([])
        result = []
        for user in users:
            if user.live_latitude and user.live_longitude:
                result.append({
                    'name': user.name,
                    'lat': user.live_latitude,
                    'lng': user.live_longitude,
                })
        return result
   

    @http.route('/client_visits/client_map', auth='user', type='http', website=True)
    def show_client_map(self):
        uid = request.env.user.id

        client = request.env['res.partner'].sudo().search([], limit=1)
        return request.render("client_visits.client_location_map_template", {
            "salesperson_id": client.name,
            "client_id": uid,
         })

    @http.route('/client_visits/get_partner_locations', type='json', auth='user')
    def get_partner_locations(self):
      
        partners = request.env['res.partner'].sudo().search([
           ('need_visit', '=', True),
            ('client_latitudes', '!=', False),
           ('client_longitudes', '!=', False),
         ])

        result = []
        for partner in partners:
            address = partner.contact_address or (
            partner.parent_id.contact_address if partner.parent_id else "No address"
             )
            result.append({
                    'id': partner.id,
                    'name': partner.name,
                    'lat': partner.client_latitudes,
                    'lng': partner.client_longitudes,
                    'address': address,
                })
        
        return {'result': result}
    


