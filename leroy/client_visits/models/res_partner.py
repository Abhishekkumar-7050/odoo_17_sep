from odoo import models, fields, api

class ResPartner(models.Model):
    _inherit = 'res.partner'


    need_visit = fields.Boolean(string="Need Visits")

    track_location = fields.Boolean(string="Track Location")
    need_visit = fields.Boolean(string="Need Visits")
    client_latitudes = fields.Float("Latitude")
    client_longitudes = fields.Float("Longitude")

    lat = fields.Float("Latitude")
    lng = fields.Float("Longitude")

    @api.model
    def get_partner_locations(self):
        partners = self.search([('lat', '!=', False), ('lng', '!=', False)])
        return [{
            'id': p.id,
            'name': p.name,
            'lat': p.lat,
            'lng': p.lng,
            'address': p.contact_address or "",
        } for p in partners]
