# -*- coding: utf-8 -*-
from odoo import http,fields, _
from odoo.http import request
from odoo.exceptions import ValidationError
from werkzeug.utils import redirect


class VendorOnboardForm(http.Controller):
    @http.route('/vendor-registration', type='http', auth='public', website=True)
    def vendor_form(self, **kw):
        return request.render('recycle_management.vendor_onboard_tmpl_view_form')

    @http.route('/website/vendor-registration', type='http', auth='public', website=True)
    def vendor_registration(self, **kw):
        try:
            existing_vendor = request.env['res.partner'].sudo().search([
                ('phone', '=', kw.get('phone_no'))
            ], limit=1)
            if existing_vendor:
                return request.render('recycle_management.vendor_already_exists_page', {})

            values = {
                'name': kw.get('name'),
                'company_type': 'person',
                'email': kw.get('email_to'),
                'phone': kw.get('phone_no'),
                'id_no': kw.get('id_no'),
                'wechat_no': kw.get('wechat_no'),
                'supplier_rank': 1,
                'is_from_website':True
            }
            request.env['res.partner'].sudo().create(values)
            return redirect('/vendor-thank-you')
        except Exception as error:
            raise ValidationError(error)

    @http.route(['/vendor/checkin/<string:vendor_uuid>'], type='http', auth='public', website=True)
    def vendor_checkin(self, vendor_uuid=None, **kwargs):
        vendor = request.env['res.partner'].sudo().search([('vendor_uuid', '=', vendor_uuid)], limit=1)
        if not vendor:
            return request.render('recycle_management.vendor_not_found', {})

        existing_checkin = request.env['check.in.out.time'].sudo().search([
        ('partner_id', '=', vendor.id),
        ('check_in_date', '!=', False),
        ('check_out_time', '=', False)
        ], limit=1)

        if existing_checkin:
            return request.render('recycle_management.vendor_already_checked_in', {
                'vendor': vendor
            })

        return request.render('recycle_management.vendor_checkin_page', {
            'vendor': vendor
        })

    @http.route(['/vendor/checkin/submit'], type='http', auth="public", website=True, csrf=False)
    def vendor_checkin_submit(self, **kw):
        vendor_id = kw.get('vendor_id')
        if vendor_id:
            vendor = request.env['res.partner'].sudo().browse(int(vendor_id))
            if vendor.exists():
                existing_checkin = request.env['check.in.out.time'].sudo().search([
                ('partner_id', '=', vendor.id),
                ('check_in_date', '!=', False),
                ('check_out_time', '=', False)
                ], limit=1)

                if existing_checkin:
                    return request.render('recycle_management.vendor_already_checked_in', {
                        'vendor': vendor
                    })
                request.env['check.in.out.time'].sudo().create({
                        'partner_id': vendor.id,
                        'check_in_date': fields.Datetime.now().date(),
                        'check_in_time': fields.Datetime.now(),
                    })
                po_vals = {
                    'partner_id': vendor.id,
                    'user_id': request.env.user.id,
                    'is_from_website': True,
                }
                request.env['purchase.order'].sudo().create(po_vals)
        return request.render('recycle_management.vendor_checkin_thankyou', {})
