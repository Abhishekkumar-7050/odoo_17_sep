from odoo import models, fields, api,_
from odoo.exceptions import ValidationError

class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    gross_weight = fields.Float(string="Gross Weight")
    net_weight = fields.Float(string="Net Weight")

    @api.constrains('product_qty', 'gross_weight', 'net_weight', 'price_unit')
    def _check_positive_values(self):
        for line in self:
            if line.product_qty < 0:
                raise ValidationError(_("Quantity cannot be negative."))
            if line.product_qty == 0:
                raise ValidationError(_("Quantity cannot be zero"))
            if hasattr(line, 'gross_weight') and line.gross_weight < 0:
                raise ValidationError(_("Gross Weight cannot be negative."))
            if hasattr(line, 'gross_weight') and line.gross_weight == 0:
                raise ValidationError(_("Gross Weight cannot be zero."))
            if hasattr(line, 'net_weight') and line.net_weight < 0:
                raise ValidationError(_("Net Weight cannot be negative."))
            if hasattr(line, 'net_weight') and line.net_weight == 0:
                raise ValidationError(_("Net Weight cannot be zero."))
            if line.price_unit < 0:
                raise ValidationError(_("Unit Price cannot be negative."))
            if line.price_unit == 0:
                raise ValidationError(_("Unit Price cannot be zero."))

    def write(self, vals):
        res = super().write(vals)
        if any(field in vals for field in ['gross_weight', 'net_weight']):
            for line in self:
                order = line.order_id
                pickings = order.picking_ids
                for picking in pickings:
                    moves = line.move_ids.filtered(lambda m: m.picking_id == picking)
                    for move in moves:
                        move.sudo().write({
                            'gross_weight': line.gross_weight,
                            'net_weight': line.net_weight,
                        })
        return res

    def create(self, vals_list):
        lines = super().create(vals_list)
        for line in lines:
            if line.gross_weight or line.net_weight:
                for move in line.move_ids:
                    move.sudo().write({
                        'gross_weight': line.gross_weight,
                        'net_weight': line.net_weight,
                    })
        return lines

    @api.depends('product_qty', 'price_unit', 'taxes_id', 'discount', 'gross_weight')
    def _compute_amount(self):
        return super()._compute_amount()

    def _prepare_base_line_for_taxes_computation(self):

        self.ensure_one()

        return self.env['account.tax']._prepare_base_line_for_taxes_computation(
            self,
            tax_ids=self.taxes_id,
            quantity=self.product_qty * self.gross_weight,
            partner_id=self.order_id.partner_id,
            currency_id=self.order_id.currency_id or self.order_id.company_id.currency_id,
            rate=self.order_id.currency_rate,
        )

    def _prepare_account_move_line(self, move=False):
        res = super()._prepare_account_move_line(move=move)
        res['gross_weight'] = self.gross_weight
        return res
