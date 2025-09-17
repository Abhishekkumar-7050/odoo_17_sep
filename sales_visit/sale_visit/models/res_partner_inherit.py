from odoo import models, fields, api

class ResPartner(models.Model):
    _inherit = 'res.partner'

    need_visit = fields.Boolean(string="Need Visit")
    track_location = fields.Boolean(string="Track Location")

    latitude = fields.Float(string="Latitude")
    longitude = fields.Float(string="Longitude")


    



    @api.model
    def get_partner_locations(self):
        partners = self.search([
            ('latitude', '!=', False),
            ('longitude', '!=', False),
            ('need_visit', '=', True)  # only show partners marked for visit
        ])
        return [{
            'id': p.id,
            'name': p.name,
            'lat': p.latitude,
            'lng': p.longitude,
            'address': p.contact_address or "",
        } for p in partners]
