import qrcode
import base64
import uuid
import re
from io import BytesIO
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class ResPartner(models.Model):
    _inherit = 'res.partner'
    _order = "create_date desc"

    is_from_website = fields.Boolean(default=False)
    wechat_no = fields.Char("WeChat No.")
    id_no = fields.Char("ID No.")
    vendor_uuid = fields.Char(
        string="Vendor UUID", 
        default=lambda self: str(uuid.uuid4()), 
        readonly=True, 
        copy=False
    )
    qr_code = fields.Binary("QR Code", readonly=True)
    qr_url = fields.Char("QR Code URL", readonly=True)
    is_sorting_order = fields.Boolean(string="Has Sorting Order", compute="_compute_has_sorting_order")

    def _compute_has_sorting_order(self):
        for rec in self:
            rec.is_sorting_order = bool(self.env['sorting.order'].search_count([('partner_id', '=', rec.id)]))

    @api.model
    def create(self, vals):
        # Ensure UUID and QR are generated on creation
        if not vals.get('vendor_uuid'):
            vals['vendor_uuid'] = str(uuid.uuid4())
        if not vals.get('id_no'):
            vals['id_no'] = self.env['ir.sequence'].next_by_code('res.partner.id.no') or 'IDN000001'
        record = super(ResPartner, self).create(vals)
        record.generate_vendor_qr_code()
        record.send_qr_email()

        return record


    def write(self, vals):
        res = super(ResPartner, self).write(vals)
        # Regenerate QR only if UUID is changed (normally shouldn't be)
        if 'vendor_uuid' in vals:
            self.generate_vendor_qr_code()
        return res

    def generate_vendor_qr_code(self):
        """Generate QR code based on vendor_uuid"""
        for rec in self:
            if not rec.vendor_uuid:
                rec.vendor_uuid = str(uuid.uuid4())
            base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
            checkin_url = f"{base_url}/vendor/checkin/{rec.vendor_uuid}"

            qr = qrcode.make(checkin_url)
            buffer = BytesIO()
            qr.save(buffer, format="PNG")
            qr_image = base64.b64encode(buffer.getvalue())
            rec.qr_code = qr_image
            rec.qr_url = checkin_url 

    def send_qr_email(self):

        """Send QR code email to the vendor without using a mail.template"""
        pdf_content, _ = self.env['ir.actions.report'].sudo()._render_qweb_pdf('recycle_management.vendor_qr_code_report', [self.id])

        attachment = self.env['ir.attachment'].create({
            'name': f'{self.name}.pdf',
            'type': 'binary',
            'datas': base64.b64encode(pdf_content),
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'application/pdf',
        })

        template = self.env.ref('recycle_management.vendor_registration_mail_template')
        template.attachment_ids = [(6, 0, [attachment.id])]
        template.send_mail(self.id, force_send=True)

    def action_show_check_in_out(self):
        """Action to show check-in/out time records for the vendor"""
        action = self.env["ir.actions.actions"]._for_xml_id("recycle_management.action_check_in_out_partner")
        return action

    def action_show_sorting_order(self):
        """Action to show sorting order for the vendor"""
        action = self.env["ir.actions.actions"]._for_xml_id("recycle_management.action_sorting_order")
        action['domain'] = [('partner_id', '=', self.id)]
        action['context'] = {'default_partner_id': self.id}
        return action

    @api.constrains('name', 'email', 'phone', 'mobile', 'wechat_no')
    def vendor_field_validation(self):
        for record in self:
            if record.name and not re.match(r"^[\p{L}\s\-']+$", record.name):
                raise ValidationError("Name can not be alphanumeric.")

            if record.email and ('@' not in record.email or '.' not in record.email):
                raise ValidationError("Invalid Email: Must contain '@' and '.'")

            if record.wechat_no:
                if not (6 <= len(record.wechat_no) <= 20):
                    raise ValidationError("WeChat Number must be between 6 and 20 characters.")

            if record.phone:
                if not record.phone.isdigit():
                    raise ValidationError("Phone number must contain only digits.")
                if len(record.phone) != 10:
                    raise ValidationError("Phone number must be exactly 10 digits.")

            if record.mobile:
                if not record.mobile.isdigit():
                    raise ValidationError("Mobile number must contain only digits.")
                if len(record.mobile) != 10:
                    raise ValidationError("Mobile number must be exactly 10 digits.")
