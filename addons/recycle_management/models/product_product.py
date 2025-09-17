from odoo import models, fields,api,_

class ProductProduct(models.Model):
    _inherit = 'product.product'

    is_from_so = fields.Boolean(string="Created From Sorting Order")

    @api.model
    def create(self, vals):
        if self.env.context.get('default_is_from_so'):
            vals['is_from_so'] = True

        kg_uom = self.env['uom.uom'].search([('name', '=', 'kg')], limit=1)
        defaults = {
            'lot_valuated': True,
            'is_storable': True,
            'type': 'consu',
            'tracking': 'lot',
            'uom_id': kg_uom.id if kg_uom else False,
        }
        for key, value in defaults.items():
            vals.setdefault(key, value)

        return super(ProductProduct, self).create(vals)
