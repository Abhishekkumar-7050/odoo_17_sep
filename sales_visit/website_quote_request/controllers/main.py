from odoo import http
from odoo.http import request

# class WebsiteSaleQuote(http.Controller):

    # @http.route('/shop/create_quotation', type='json', auth="public", website=True)
    # def create_lead_from_cart(self, **kwargs):
    #     """
    #     This controller takes the user's current cart, creates a CRM Lead from it,
    #     clears the cart, and returns a success response.
    #     """
    #     # 1. Get the current cart (sale.order)
    #     order = request.website.sale_get_order()

    #     if not order or not order.order_line:
    #         return {'success': False, 'error': 'Your cart is empty.'}

    #     # 2. Prepare the information for the CRM Lead
    #     # import pdb;pdb.set_trace()
    #     partner = order.partner_id
    #     lead_name = f"Website Quote Request from {partner.name or 'a guest customer'}"
        
    #     # Build a detailed description from the cart lines for the lead's internal note
    #     description_lines = [f"This lead was generated from website cart {order.name}.\n"]
    #     description_lines.append("Products Requested:")
    #     for line in order.order_line:
    #         description_lines.append(
    #             f"- {line.product_id.display_name} | "
    #             f"Quantity: {line.product_uom_qty} | "
    #             f"Price: {line.price_total} {order.currency_id.symbol}"
    #         )
    #     description_lines.append(f"\nCart Total: {order.amount_total} {order.currency_id.symbol}")
    #     description = "\n".join(description_lines)

    #     lead_values = {
    #         'name': lead_name,
    #         'partner_name': partner.name,
    #         'email_from': partner.email,
    #         'phone': partner.phone,
    #         'description': description,
    #         'type': 'lead',  # Can be 'lead' or 'opportunity'
    #         # You can also link it to a sales team, e.g., 'team_id': 1
    #     }

    #     # 3. Create the CRM Lead (using sudo for permissions, as the public user can't create leads)
    #     result = request.env['crm.lead'].sudo().create(lead_values)

    #     print(result)
        
        

    #     # 4. Clear the user's cart from the session
    #     request.session['sale_order_id'] = None

    #     # 5. Return a success response to the JavaScript
    #     return {
    #         'success': True,
    #         'redirect_url': '/shop/confirmation',
    #     }



class WebsiteQuoteRequest(http.Controller):
    @http.route('/shop/create_lead', type='json', auth="public", website=True)
    def create_lead_from_cart(self, **kwargs):
        """
        This controller takes the user's cart, creates a CRM Lead from it,
        clears the cart, and returns a success response.

        """
        import pdb;pdb.set_trace()
        order = request.website.sale_get_order()

        if not order or not order.order_line:
            return {'success': False, 'error': 'Your cart is empty.'}

        partner = order.partner_id
        lead_name = f"Website Quote Request from {partner.name or 'a guest customer'}"
        
        description_lines = [f"This lead was generated from website cart {order.name}.\n"]
        description_lines.append("Products Requested:")
        for line in order.order_line:
            description_lines.append(
                f"- {line.product_id.display_name} | "
                f"Quantity: {line.product_uom_qty} | "
                f"Price: {line.price_total} {order.currency_id.symbol}"
            )
        description_lines.append(f"\nCart Total: {order.amount_total} {order.currency_id.symbol}")
        description = "\n".join(description_lines)

        lead_values = {
            'name': lead_name,
            'partner_name': partner.name,
            'email_from': partner.email,
            'phone': partner.phone,
            'description': description,
            'type': 'lead',
        }

        result =request.env['crm.lead'].sudo().create(lead_values)
        print(result)
        request.session['sale_order_id'] = None

        return {
            'success': True,
            'redirect_url':'/shop/quoteredirect_url', # Or a custom thank you page
        }
    
    # Add this new method to your controller class
    @http.route('/shop/quoteredirect_url', type='http', auth="public", website=True)
    def quote_thank_you(self, **kwargs):
        """ This new controller displays our custom confirmation page. """
        return request.render('website_quote_request.quote_request_confirmation_page', {})
        
