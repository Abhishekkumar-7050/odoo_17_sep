import logging
import pprint
from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)

class TapController(http.Controller):
    _return_url = '/payment/tap/return'
    _webhook_url = '/payment/tap/webhook'

    @http.route(_return_url, type='http', auth='public', csrf=False, save_session=False)
    def tap_return_from_checkout(self, **data):
        """Handle the return from Tap after a payment attempt."""
        _logger.info("Handling Tap return with data:\n%s", pprint.pformat(data))
        request.env['payment.transaction']._handle_notification_data('tap', data)
        return request.redirect('/payment/status')

    @http.route(_webhook_url, type='json', auth='public', csrf=False)
    def tap_webhook(self, **kwargs):
        """Handle webhook notifications from Tap."""
        data = request.jsonrequest
        _logger.info("Handling Tap webhook with data:\n%s", pprint.pformat(data))
        try:
            request.env['payment.transaction']._handle_notification_data('tap', data)
        except Exception as e:
            _logger.exception("Failed to handle Tap webhook notification: %s", e)
        
        return http.Response(status=200)


        










# controllers/main.py
# import requests
# import json
# from odoo import http
# from odoo.http import request


# # from psycopg2.errors import LockNotAvailable

# # from odoo import _
# # from odoo.exceptions import AccessError, MissingError, UserError, ValidationError
# # from odoo.fields import Command
# # from odoo.http import request, route
# # from odoo.tools import SQL

# from odoo.addons.payment.controllers import portal as payment_portal




# # class CustomPaymentPortal(payment_portal.PaymentPortal):

# #     @http.route('/shop/payment/transaction/<int:order_id>', type='json', auth='public', website=True)
# #     def shop_payment_transaction(self, order_id, access_token, **kwargs):
        
# #         print(f"Custom Payment Portal: Creating transaction for order {order_id}")

      
# #         result = super().shop_payment_transaction(order_id, access_token, **kwargs)

       
# #         result['custom_note'] = "This is a custom response from your module."

# #         return result


# class TapRedirectController(http.Controller):

#     @http.route('/payment/tap/init', type='json', auth='public')
#     def tap_redirect_init(self, **kwargs):
       
#         reference = kwargs.get("reference")
        
#         tx = request.env['payment.transaction'].sudo().search([("reference", "=", reference)], limit=1)


#         # Tap API request data
#         payload = {
#             "amount": int(tx.amount),  # Tap expects amount in minor units (fils)
#             "currency": tx.currency_id.name,
#             "customer_initiated": True,
#             "threeDSecure": True,
#             "save_card": False,
#             "description": tx.reference,
#             "metadata": {
#                 "odoo_tx_id": tx.id
#             },
#             "receipt": {
#                 "email": False,
#                 "sms": False
#             },
#             "reference": {
#                 "transaction": f"odoo_tx_{tx.id}",
#                 "order": f"odoo_so_{tx.sale_order_ids.id if tx.sale_order_ids else '00'}"
#             },
#             "customer": {
#                 "first_name": tx.partner_id.name or "Customer",
#                 "middle_name": "",
#                 "last_name": "Odoo",
#                 "email": tx.partner_email or "test@example.com",
#                 "phone": {
#                     "country_code": "965",  # or use dynamic from partner
#                     "number": "51234567"    # fake test number for now
#                 }
#             },
#             "source": {
#                 "id": "src_card"
#             },
#             "post": {
#                 "url": request.httprequest.host_url + "payment/tap/post"
#             },
#             "redirect": {
#                 "url": request.httprequest.host_url + "payment/tap/return"
#             }
#         }
#             # Get the payment provider and secret key
#         provider = tx.provider_id
#         secret_key = provider.tap_secret_key 

#         headers = {
#             "Authorization": f"Bearer {secret_key}",
#             "Content-Type": "application/json",
#             "accept": "application/json"
#         }


#      # This assumes you've added a `tap_secret_key` field to payment.provider

#         headers = {
#             "accept": "application/json",
#             "Authorization": f"Bearer {secret_key}",
#             "Content-Type": "application/json"
#             }

#         response = requests.post("https://api.tap.company/v2/charges", json=payload, headers=headers)
#         response.raise_for_status()

#         tap_data = response.json()
#         tx.write({
#             'tap_charge_id': tap_data['id'],
#             'state': 'pending',
#         })

#         return {
#             'tap_redirect_url': tap_data['transaction']['url']
#         }



#     @http.route('/payment/tap/return', type='http', auth='public', csrf=False)
#     def tap_return(self, **kwargs):
#         # import pdb; pdb.set_trace()
#         tx_id = kwargs.get('tap_id')
#         tx = request.env['payment.transaction'].sudo().search([('tap_charge_id', '=', tx_id)], limit=1)

#         if not tx:
#             return request.render("payment_tap.payment_failed")

#         provider = tx.provider_id
#         secret_key = provider.tap_secret_key 

#         headers = {
#                 "Authorization": f"Bearer {secret_key}",
#                 "Content-Type": "application/json",
#                 "accept": "application/json"
#             }


#         response = requests.get(f"https://api.tap.company/v2/charges/{tx_id}", headers=headers)
#         charge_data = response.json()

#         if charge_data['status'] == 'CAPTURED':
#             tx._set_done()
#             return request.redirect('/payment/status')

#         else:
#             tx._set_canceled()
#             # return request.render("payment_tap.payment_failed")
        
#         return request.redirect('/payment/status')

