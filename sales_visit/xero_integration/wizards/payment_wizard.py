from odoo import models, fields

class XeroPaymentSyncWizard(models.TransientModel):
    _name = 'xero.payment.sync.wizard'
    _description = 'Xero Payment Import/Export Wizard'

    operation = fields.Selection([
        ('import', 'Import Payments from Xero'),
        ('export', 'Export Payments to Xero')
    ], string="Operation", required=True, default='import')

    def action_confirm_sync(self):
        """
        Executes the payment import or export operation.
        """
        self.ensure_one()
        
        connector = self.env['xero.api.connector']

        if self.operation == 'import':
            connector._import_xero_payments()
        elif self.operation == 'export':
            connector._export_odoo_payments()

        return {'type': 'ir.actions.act_window_close'}