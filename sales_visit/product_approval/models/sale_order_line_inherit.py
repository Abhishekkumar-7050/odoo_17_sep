# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    @api.constrains('product_id')
    def _check_product_approval_state(self):
        """
        This is the server-side validation.
        It runs on create and write and will block any unapproved product.
        """
        for line in self:
            # Check if a product is set and if its state is not 'approved'
            if line.product_id and line.product_id.state != 'approved':
                # Raise an error that stops the transaction
                raise ValidationError(
                    "Validation Error: You cannot add the product to a sales order "
                    "because it has not been approved. Please use approved products only."
                )
            
class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    def _validate_product_approval(self):
        for line in self:
            if line.product_id and hasattr(line.product_id, 'state') and line.product_id.state != 'approved':
                raise ValidationError(
                    "Validation Error on Purchase Order: The product  is not approved.")

    @api.model_create_multi
    def create(self, vals_list):
        records = super(PurchaseOrderLine, self).create(vals_list)
        records._validate_product_approval()
        return records

    def write(self, vals):
        result = super(PurchaseOrderLine, self).write(vals)
        self._validate_product_approval()
        return result
    

class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    def _validate_product_approval(self):
        for line in self:
            if line.product_id and hasattr(line.product_id, 'state') and line.product_id.state != 'approved':
                raise ValidationError(
                    "Validation Error on Invoice: The product  is not approved."
                )

    @api.model_create_multi
    def create(self, vals_list):
        records = super(AccountMoveLine, self).create(vals_list)
        records._validate_product_approval()
        return records

    def write(self, vals):
        result = super(AccountMoveLine, self).write(vals)
        self._validate_product_approval()
        return result