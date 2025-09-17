# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    state = fields.Selection([
        ('draft', 'Draft'),
        ('under_approval', 'Under Approval'),
        ('approved', 'Approved'),
        ('not_approved', 'Not Approved'),
    ], string='Status', index=True, default='draft', tracking=True)

    @api.model_create_multi
    def create(self, vals_list):
        # Check if the current user has the 'Product Manager' group.
        if not self.env.user.has_group('product_approval.group_product_manager'):
            # If they don't, raise a ValidationError, which shows a friendly pop-up.
            raise ValidationError("Only a Product Manager can create new products. Please request the creation of a new product.")
        
        # If the user is a manager, the original logic will run.
        records = super(ProductTemplate, self).create(vals_list)
        for record in records:
            # Since only managers can create, we can approve it automatically.
            record.state = 'under_approval'
        
        return records
    

class ProductProduct(models.Model):
    _inherit = 'product.product'

    @api.model_create_multi
    def create(self, vals_list):
        # Use the same validation check here.
        if not self.env.user.has_group('product_approval.group_product_manager'):
            raise ValidationError("Only a Product Manager can create new products. Please request the creation of a new product.")

        records = super(ProductProduct, self).create(vals_list)
        for record in records:
            record.product_tmpl_id.state = 'under_approval'
        
        return records
