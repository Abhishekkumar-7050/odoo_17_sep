from odoo import models, fields

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    maximum_allowed_distance_miles = fields.Float(
        string='Maximum Allowed Distance in Miles',
        help='Maximum allowed distance between the employee and the customer in miles.',
        config_parameter='client_visits.maximum_allowed_distance_miles'
    )
