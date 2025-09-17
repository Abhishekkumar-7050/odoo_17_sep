from odoo import models, fields,_

class CheckInOutTime(models.Model):
    _name = 'check.in.out.time'
    _description = 'Check In Out Time'

    partner_id = fields.Many2one('res.partner', string='Vendor', required=True)
    check_in_date = fields.Date(string='Date')
    check_in_time = fields.Datetime(string='Check In Date Time')
    check_out_time = fields.Datetime(string='Check Out Date Time')

    def _cron_set_supplier_checkout_time(self):
        """Cron job to set check out time for suppliers"""
        records = self.search([('check_out_time', '=', False), ('check_in_time', '!=', False)])
        for rec in records:
            rec.check_out_time = fields.Datetime.now()

