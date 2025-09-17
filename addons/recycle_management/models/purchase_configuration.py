from odoo import models,fields,api,_
from datetime import datetime, timedelta,time, date
from odoo.exceptions import ValidationError
import pytz

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    check_out_time = fields.Char(related="company_id.check_out_time", string="Check Out Time", readonly=False)
    is_auto_create_so = fields.Boolean(string="Sorting Order",config_parameter='recycle_management.is_auto_create_so')


class ResConfigSettings(models.Model):
    _inherit = 'res.company'

    check_out_time = fields.Char(string="Check Out Time")

    @api.constrains('check_out_time')
    def _update_cron_nextcall_from_checkout(self):
        """Update the cron job's nextcall based on the check_out_time in Asia/Kolkata timezone."""
        if self.check_out_time:
            try:
                check_out_time_obj = datetime.strptime(self.check_out_time, "%H:%M:%S").time()
                naive_dt = datetime.combine(date.today(), check_out_time_obj)
                local_tz = pytz.timezone('Asia/Kolkata')
                local_dt = local_tz.localize(naive_dt)
                utc_dt = local_dt.astimezone(pytz.utc)
                if utc_dt < datetime.utcnow().replace(tzinfo=pytz.utc):
                    utc_dt += timedelta(days=1)
                cron = self.env.ref('recycle_management.ir_cron_set_checkout_time')
                cron.nextcall = utc_dt.replace(tzinfo=None)

            except Exception as e:
                raise ValidationError(_(f"Failed to set cron time from check_out_time: {str(e)}"))
