from odoo import models, fields

class ResUsers(models.Model):
    _inherit = 'res.users'

    live_latitude = fields.Float(string="Live Latitude")
    live_longitude = fields.Float(string="Live Longitude")


    
