from odoo import models, fields,_, api
from odoo.exceptions import ValidationError

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    incoming_gross_weight = fields.Char(string='Incoming Gross Weight')
    yield_percent = fields.Float(string="Yield" , readonly=True)

    @api.model
    def create(self, vals):
        picking = super().create(vals)
        if picking.origin:
            # Try to find the purchase order based on origin (name of PO)
            purchase_order = self.env['purchase.order'].search([('name', '=', picking.origin)], limit=1)
            if purchase_order:
                picking.incoming_gross_weight = purchase_order.incoming_gross_weight
                picking.yield_percent = purchase_order.yield_percent
        return picking

class StockMove(models.Model):
    _inherit = 'stock.move'

    gross_weight = fields.Float(string="Gross Weight")
    net_weight = fields.Float(string="Net Weight")
    sorting_order_id = fields.Many2one('sorting.order', string='Sorting Order')

    @api.constrains('gross_weight', 'net_weight','quantity')
    def _check_weights_non_negative(self):
        for record in self:
            if record.gross_weight is not None and record.gross_weight < 0:
                raise ValidationError(_("Gross Weight cannot be negative."))
            if record.net_weight is not None and record.net_weight < 0:
                raise ValidationError(_("Net Weight cannot be negative."))
            if record.quantity is not None and record.quantity < 0:
                raise ValidationError(_("Quantity cannot be negative."))


    @api.model
    def create(self, vals):
        res = super(StockMove, self).create(vals)
        Lot = self.env['stock.lot']

        for move in res:
            picking = move.picking_id
            if picking and picking.state not in ('done', 'cancel'):
                products = picking.move_line_ids.mapped('product_id')
                for product in products:
                    existing_lot = picking.move_line_ids.filtered(
                        lambda ml: ml.product_id == product and ml.lot_id
                    ).mapped('lot_id')
                    if existing_lot:
                        lot = existing_lot[0]  
                    else:

                        lot_name = self._generate_unique_lot_name(product.id)
                        lot = Lot.create({
                            'name': lot_name,
                            'product_id': product.id,
                            'product_qty': product.quantity,
                            'company_id': move.company_id.id,
                        })
                    for ml in picking.move_line_ids.filtered(lambda ml: ml.product_id == product and not ml.lot_id):
                        ml.lot_id = lot.id

        return res

    def write(self, vals):
        res = super(StockMove, self).write(vals)
        Lot = self.env['stock.lot']

        for move in self:
            picking = move.picking_id
            if picking and picking.state not in ('done', 'cancel'):
                products = picking.move_line_ids.mapped('product_id')
                for product in products:
                    existing_lot = picking.move_line_ids.filtered(
                        lambda ml: ml.product_id == product and ml.lot_id
                    ).mapped('lot_id')
                    if existing_lot:
                        lot = existing_lot[0]
                    else:
                        lot_name = self._generate_unique_lot_name(product.id)
                        lot = Lot.create({
                            'name': lot_name,
                            'product_id': product.id,
                            'company_id': move.company_id.id,
                        })
                    for ml in picking.move_line_ids.filtered(lambda ml: ml.product_id == product and not ml.lot_id):
                        ml.lot_id = lot.id

        return res

    @api.model
    def _generate_unique_lot_name(self, product_id):
        Sequence = self.env['ir.sequence']
        Lot = self.env['stock.lot']
        lot_name = Sequence.next_by_code('stock.lot')
        while Lot.search([('name', '=', lot_name)], limit=1):
            lot_name = Sequence.next_by_code('stock.lot')
        
        return lot_name
