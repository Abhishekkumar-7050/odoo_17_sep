from odoo import models, fields,_,api
from odoo.exceptions import ValidationError

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'
    _order = "create_date desc"

    incoming_gross_weight = fields.Char(string='Incoming Gross Weight',compute='_compute_incoming_gross_weight', store=True)
    yield_percent = fields.Float(string="Yield" , compute='_compute_yield_percent', store=True)
    is_from_website = fields.Boolean(string="Created From Website", default=False)

    @api.depends('order_line.gross_weight')
    def _compute_incoming_gross_weight(self):
        for order in self:
            total_gross_weight = sum(line.gross_weight for line in order.order_line if line.gross_weight)
            order.incoming_gross_weight = str(total_gross_weight) if total_gross_weight else '0.0'

    @api.depends('order_line.gross_weight', 'order_line.net_weight', 'order_line.product_qty')
    def _compute_yield_percent(self):
        for order in self:
            total_yield = 0.0
            total_qty = 0.0
            for line in order.order_line:
                gross = float(line.gross_weight)
                net = float(line.net_weight)
                qty = float(line.product_qty)
                if qty > 0:
                    line_yield = ((gross - (gross - net)) / qty) * 100
                    total_yield += line_yield * qty
                    total_qty += qty
            order.yield_percent = (total_yield / total_qty) if total_qty else 0.0

    @api.constrains('date_planned')
    def purchase_validation(self):
        for order in self:
            if order.date_approve and  order.date_planned:
                if order.date_planned < order.date_approve:
                    raise  ValidationError(_(
                        "Expected arrival date can not be less than confirmation date."
                    ))

    def action_create_invoice(self):
        for order in self:
            unvalidated_receipts = order.picking_ids.filtered(
                    lambda p: p.picking_type_id.code == 'incoming' and p.state in ['draft','waiting','confirmed','assigned']
                )
            if unvalidated_receipts:
                raise ValidationError(_(
                    "The receipt must be validated before you can create the bill."
                ))
            res = super().action_create_invoice()
            for invoice in order.invoice_ids:
                invoice.write({
                    'incoming_gross_weight': order.incoming_gross_weight,
                    'yield_percent': order.yield_percent,
                })
                for line in invoice.invoice_line_ids:
                    po_line = line.purchase_line_id
                    if po_line:
                        line.write({
                            'gross_weight': po_line.gross_weight,
                            'net_weight': po_line.net_weight,
                        })
        return res

    def button_confirm(self):
        old_picking_ids = self.mapped('picking_ids').ids
        res = super(PurchaseOrder, self).button_confirm()
        new_picking_ids = self.mapped('picking_ids').filtered(lambda p: p.id not in old_picking_ids)

        for order in self:
            if not order.order_line:
                raise ValidationError(_("Please add at least one product before confirming the Purchase Order."))

            pickings = new_picking_ids.filtered(lambda p: p.purchase_id.id == order.id and p.state not in ('done', 'cancel'))
            for picking in pickings:
                picking.sudo().write({
                    'incoming_gross_weight': order.incoming_gross_weight,
                    'yield_percent': order.yield_percent,
                })

                for move in picking.move_ids_without_package.filtered(lambda m: m.product_id.tracking != 'none'):
                    po_line = move.purchase_line_id
                    if po_line:
                        move.sudo().write({
                            'gross_weight': po_line.gross_weight,
                            'net_weight': po_line.net_weight,
                        })
        return res





  

