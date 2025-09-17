from odoo import http
from odoo.http import request
import logging

_logger = logging.getLogger(__name__)

class HomePageController(http.Controller):

    def build_category_tree(self, category):
        """ Recursively build category → subcategories tree """
        return {
            'id': category.id,
            'name': category.name,
            'children': [self.build_category_tree(child) for child in category.child_id]
        }

    @http.route('/', type='http', auth='public', website=True, sitemap=True)
    def home_page(self, **post):
        try:
            parents = request.env['product.public.category'].sudo().search([('parent_id', '=', False)])
            category_tree = [self.build_category_tree(cat) for cat in parents]

            products = request.env['product.template'].sudo().search(
                [('website_published', '=', True)], 
                limit=10, 
                order="create_date desc"
            )

            return request.render('cam_website.homepage_view', {
                'category_tree': category_tree,
                'categories': parents,
                'products': products,
            })
        except Exception as e:
            _logger.error(f"Error: {str(e)}")
            return "Error: Something went wrong."

    @http.route('/shop/create_lead', type='json', auth="public", website=True)
    def create_lead(self, **kwargs):
        order = request.website.sale_get_order()
        try:
            partner = order.partner_id
            lead_vals = {
                'name': f"Website Lead - {partner.name}",
                'partner_id': partner.id,
                'contact_name': partner.name,
                'email_from': partner.email or '',
                'phone': partner.phone or '',
                'order_ids': [(6, 0, order.ids)] if order else False,
            }
            request.env['crm.lead'].sudo().create(lead_vals)


        except Exception as e:
            return {'success': False, 'error': str(e)}

        return {
        'success': True,
        'redirect_url':'/shop/quoteredirect_url',
    }

    @http.route('/shop/quoteredirect_url', type='http', auth="public", website=True)
    def quote_thank_you(self, **kwargs):
        """ This new controller displays our custom confirmation page. """
        return request.render('cam_website.quote_request_confirmation_page', {})

    @http.route('/shop/quote_request/page', type='http', auth="public", website=True)
    def quote_page(self, **kwargs):
        """ This controller displays the quote request form. """
        return request.render('cam_website.quote_request_page', {})

    @http.route('/shop/quote_request/submit', type='http', auth="public", website=True, methods=['POST'], csrf=False)
    def quote_submit(self, **post):
        """ Handle form submission, create/update partner and create lead """
        order = request.website.sale_get_order()
        name = post.get('name')
        email = post.get('email')
        phone = post.get('phone')
        comment = post.get('comment')

        Partner = request.env['res.partner'].sudo()

        partner = Partner.search([('email', '=', email)], limit=1)

        if partner:

            partner.write({
                'name': name or partner.name,
                'phone': phone or partner.phone,
            })
        else:
            partner = Partner.create({
                'name': name,
                'email': email,
                'phone': phone,
            })
 
        request.env['crm.lead'].sudo().create({
            'name': f"Quote Request from {name}",
            'contact_name': name,
            'partner_id': partner.id,
            'email_from': email,
            'phone': phone,
            'description': comment,
            'order_ids': [(6, 0, order.ids)] if order else False,
        })

        sale_order = request.website.sale_get_order()
        if sale_order:
            sale_order.partner_id = partner.id

        return request.redirect('/shop/quote_request/thank_you')


    @http.route('/shop/quote_request/thank_you', type='http', auth="public", website=True)
    def thank_you(self, **kwargs):
        """ Simple thank you page """
        return request.render('cam_website.quote_request_confirmation_page', {})
