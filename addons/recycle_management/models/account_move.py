from odoo import models, fields,api,_
from odoo.exceptions import ValidationError


class AccountMove(models.Model):
    _inherit = 'account.move'

    incoming_gross_weight = fields.Char(string='Incoming Gross Weight')
    yield_percent = fields.Float(string='Yield' ,readonly=True)

    def action_post(self):
        res = super(AccountMove, self).action_post()

        for move in self:
            if move.move_type == 'in_invoice' and move.payment_state:
                auto_create = self.env['ir.config_parameter'].sudo().get_param('recycle_management.is_auto_create_so')
                if auto_create in ['1', 'True', True]:
                    purchase_order = False
                    if move.invoice_origin:
                        purchase_order = self.env['purchase.order'].search([('name', '=', move.invoice_origin)], limit=1)
                    gross_product_id = False
                    gross_weight = 0.0
                    lot_no_id = False

                    if purchase_order:
                        po_lines = purchase_order.order_line
                        if po_lines:
                            first_line = po_lines[0]
                            gross_product_id = first_line.product_id.id
                            gross_weight = first_line.product_id.qty_available or 0.0

                            for move_line in first_line.move_ids.mapped('move_line_ids'):
                                if move_line.lot_id:
                                    lot_no_id = move_line.lot_id.id
                                    break

                    self.env['sorting.order'].create({
                        'name': 'New',
                        'is_auto_create': True,
                        'partner_id': move.partner_id.id,
                        'purchase_order_id': purchase_order.id if purchase_order else False,
                        'gross_product_id': gross_product_id,
                        'gross_weight': gross_weight,
                        'lot_no_id': lot_no_id,
                        'yield_percent': purchase_order.yield_percent if purchase_order else 0.0,
                    })

        return res

    def _prepare_product_base_line_for_taxes_computation(self, product_line):
        """ Convert an account.move.line having display_type='product' into a base line for the taxes computation.

        :param product_line: An account.move.line.
        :return: A base line returned by '_prepare_base_line_for_taxes_computation'.
        """
        self.ensure_one()
        is_invoice = self.is_invoice(include_receipts=True)
        sign = self.direction_sign if is_invoice else 1
        if is_invoice:
            rate = self.invoice_currency_rate
        else:
            rate = (abs(product_line.amount_currency) / abs(product_line.balance)) if product_line.balance else 0.0

        return self.env['account.tax']._prepare_base_line_for_taxes_computation(
            product_line,
            price_unit=product_line.price_unit if is_invoice else product_line.amount_currency,
            quantity=product_line.quantity * product_line.gross_weight if is_invoice else 1.0,
            discount=product_line.discount if is_invoice else 0.0,
            rate=rate,
            sign=sign,
            special_mode=False if is_invoice else 'total_excluded',
        )

class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    gross_weight = fields.Float(string="Gross Weight")
    net_weight = fields.Float(string="Net Weight")

    @api.constrains('quantity')
    def _check_positive_values(self):
        for line in self:
            if line.quantity < 0:
                raise ValidationError(_("Quantity cannot be negative."))
            if hasattr(line, 'gross_weight') and line.gross_weight < 0:
                raise ValidationError(_("Gross Weight cannot be negative."))
            if hasattr(line, 'net_weight') and line.net_weight < 0:
                raise ValidationError(_("Net Weight cannot be negative."))
            if line.price_unit < 0:
                raise ValidationError(_("Unit Price cannot be negative."))
