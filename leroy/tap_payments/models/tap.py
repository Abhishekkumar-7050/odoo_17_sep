# Part of Odoo. See LICENSE file for full copyright and licensing details.
import requests
from odoo import _, api, fields, models
from odoo.exceptions import UserError
import logging
_logger = logging.getLogger(__name__)



class PaymentProvider(models.Model):
    _inherit = 'payment.provider'

    code = fields.Selection(
        selection_add=[('tap', 'Tap Payments')],
        ondelete={'tap': 'set default'}
    )

    # === Tap API Credentials === #
    tap_secret_key = fields.Char("Tap Secret Key", groups="base.group_system")

    def _tap_make_request(self, endpoint, payload=None, method='POST'):
        """
        Make a request to Tap API at the specified endpoint.
        :param str endpoint: The endpoint to be reached by the request.
        :param dict payload: The payload of the request.
        :param str method: The HTTP method of the request.
        :return The JSON-formatted content of the response.
        :rtype: dict
        """
        self.ensure_one()
        url = urls.url_join(self._get_tap_api_url(), endpoint)
        headers = {
            'Authorization': f'Bearer {self.tap_secret_key}',
            'Content-Type': 'application/json'
        }
        
        try:
            if method == 'GET':
                response = requests.get(url, params=payload, headers=headers, timeout=10)
            else: # POST
                response = requests.post(url, json=payload, headers=headers, timeout=20)
            
            response.raise_for_status()
        except requests.exceptions.HTTPError as e:
            _logger.exception(
                "Invalid API request at %s with data:\n%s", url, pprint.pformat(payload),
            )
            raise ValidationError("Tap: " + _("The communication with the API failed. Please check your credentials."))
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
            _logger.exception("Unable to reach endpoint at %s", url)
            raise ValidationError("Tap: " + _("Could not establish the connection to the API."))
        
        return response.json()
    

    @api.model
    def _get_tap_api_url(self):
        return "https://api.tap.company/v2/charges"

    def action_test_tap_connection(self):
        self.ensure_one()

        if self.code != 'tap':
            return

        secret_key = self.tap_secret_key
        if not secret_key:
            raise UserError(_("Please set the Tap Secret Key first."))

        url = "https://api.tap.company/v2/charges/"

        payload = {
            "amount": 1,
            "currency": "KWD",
            "customer_initiated": True,
            "threeDSecure": True,
            "save_card": False,
            "description": "Test Description",
            "metadata": {
                "udf1": "Metadata 1"
            },
            "receipt": {
                "email": False,
                "sms": False
            },
            "reference": {
                "transaction": "txn_01",
                "order": "ord_01"
            },
            "customer": {
                "first_name": "test",
                "middle_name": "test",
                "last_name": "test",
                "email": "test@test.com",
                "phone": {
                    "country_code": 965,
                    "number": 51234567
                }
            },
            # Remove "merchant" if unsure or getting 404
            "source": {
                "id": "src_card"  # safer than src_all
            },
            "post": {
                "url": "https://yourwebsite.com/post_url"
            },
            "redirect": {
                "url": "https://yourwebsite.com/redirect_url"
            }
        }

        headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "Authorization": f"Bearer {secret_key}"
        }

        try:
            response = requests.post(url, json=payload, headers=headers)

            if response.status_code == 200:
                message = _("Connection to Tap was successful.")
                notif_type = 'success'
            else:
                message = _("Tap connection failed: %s") % response.text
                notif_type = 'danger'

        except Exception as e:
            message = _("Error occurred while connecting to Tap: %s") % str(e)
            notif_type = 'danger'

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Tap Payments'),
                'message': message,
                'type': notif_type,
                'sticky': False,
            }
        }


# Module: payment
# File: addons/payment/models/payment_transaction.py
import requests
from werkzeug import urls

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError



class PaymentTransaction(models.Model):
    _inherit = "payment.transaction"
    _description = "Payment Transaction"

    tap_charge_id = fields.Char("Tap Charge ID", readonly=True)



    @api.model
    def _get_tx_from_notification_data(self, provider_code, notification_data):
        """
        Override of payment to find the transaction based on Tap's data.
        """
        if provider_code != 'tap':
            return super()._get_tx_from_notification_data(provider_code, notification_data)

        provider_ref = notification_data.get('id') or notification_data.get('tap_id')
        if not provider_ref:
            raise ValidationError("Tap: " + _("Received notification data with missing charge ID."))
        
        tx = self.search([('provider_reference', '=', provider_ref), ('provider_code', '=', 'tap')])
        if not tx:
            raise ValidationError("Tap: " + _("No transaction found matching provider reference %s.", provider_ref))
        return tx

    def _get_specific_rendering_values(self, processing_values):
        """Override of payment to return Tap-specific rendering values."""
        res = super()._get_specific_rendering_values(processing_values)
        if self.provider_code != 'tap':
            return res

        base_url = self.provider_id.get_base_url()
        return_url = urls.url_join(base_url, '/payment/tap/return')
        webhook_url = urls.url_join(base_url, '/payment/tap/webhook')
        
        payload = {
            'amount': self.amount,
            'currency': self.currency_id.name,
            'customer_initiated': True,
            'threeDSecure': True,
            'save_card': False,
            'description': self.reference,
            'statement_descriptor': self.reference,
            'reference': {'transaction': self.reference, 'order': self.reference},
            'customer': {'first_name': self.partner_name, 'email': self.partner_email},
            'source': {'id': 'src_all'},
            'redirect': {'url': return_url},
            'post': {'url': webhook_url}
        }

        response_data = self.provider_id._tap_make_request('charges', payload=payload, method='POST')
        
        redirect_url = response_data.get('transaction', {}).get('url')
        if not redirect_url:
            raise ValidationError(_("Tap payment service returned an invalid response."))

        self.provider_reference = response_data.get('id')
        # import pdb; pdb.set_trace()
        parsed_url = urls.url_parse(redirect_url)
        params = dict(parsed_url.decode_query())
        base_redirect_url = f"{parsed_url.scheme}://{parsed_url.netloc}{parsed_url.path}"
        

        return {'api_url': base_redirect_url, 'url_params': params}

    def _process_notification_data(self, notification_data):
        """
        Override of payment to process the notification data from Tap.
        """
        if self.provider_code != 'tap':
            return super()._process_notification_data(notification_data)

        # Verify the notification data by fetching the charge from Tap's API
        charge_id = notification_data.get('id') or notification_data.get('tap_id')
        verified_data = self.provider_id._tap_make_request(f'charges/{charge_id}', method='GET')
        
        status = verified_data.get('status')
        if status == 'CAPTURED':
            self._set_done()
        elif status in ['DECLINED', 'FAILED', 'CANCELLED', 'ABANDONED', 'TIMEDOUT', 'UNKNOWN']:
            error_message = verified_data.get('response', {}).get('message', _('Payment was unsuccessful.'))
            self._set_canceled(f"Tap: {error_message}")
        elif status == 'INITIATED':
            self._set_pending()
        else:
            _logger.info("Received unhandled transaction status: %s", status)
            self._set_error(_("Received an unhandled transaction status: %(status)s", status=status))







