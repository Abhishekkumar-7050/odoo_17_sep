from odoo import models, fields

class VisitTypeOption(models.Model):
    _name = 'visit.type'
    _description = 'Visit Type Option'

    name = fields.Char(string='Option Name', required=True)
    points = fields.Integer(string='Points', default=0)


