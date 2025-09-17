from odoo import models, fields, api
from odoo.osv import expression

class ResPartner(models.Model):
    _inherit = 'res.partner'

    customer_number = fields.Char(string='Customer Number')
    tax_id_expiration_date = fields.Date(string='Tax ID Expiration Date')




    phone_mobile_search = fields.Char(
        string='Phone/Mobile Search',
        compute='_compute_phone_mobile_search',
        store=False  # No need to store if just for search UI
    )

    def _compute_phone_mobile_search(self):
        for partner in self:
            partner.phone_mobile_search = f"{partner.phone or ''} {partner.mobile or ''}"
class ProductPricelist(models.Model):
    _inherit = 'product.pricelist'

    pricelist_type = fields.Selection([
        ('retail', 'Retail'),
        ('wholesale', 'Wholesale'),
        ('natures_warehouse', 'Natures Warehouse'),
        ('employees', 'Employees'),
    ], string='Pricelist Type')
