from odoo import models, fields, api

class ResPartner(models.Model):
    _name = 'res.partner'
    _inherit = 'res.partner'

    customer_number = fields.Char(string='Customer Number')
    tax_id_expiration_date = fields.Date(string='Tax ID Expiration Date')


class ProductPricelist(models.Model):
    _inherit = 'product.pricelist'

    pricelist_type = fields.Selection([
        ('retail', 'Retail'),
        ('wholesale', 'Wholesale'),
        ('natures_warehouse', 'Natures Warehouse'),
        ('employees', 'Employees'),
    ], string='Pricelist Type')