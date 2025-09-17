# Part of Odoo. See LICENSE file for full copyright and licensing details.
import requests
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class PaymentProvider(models.Model):
    _inherit = 'payment.provider'

    code = fields.Selection(
        selection_add=[('tap', 'Tap Payments')],
        ondelete={'tap': 'set default'}
    )

    # === Tap API Credentials === #
    tap_secret_key = fields.Char("Tap Secret Key", groups="base.group_system")
    tap_publishable_key = fields.Char("Tap Publishable Key", groups="base.group_system")
    tap_encryption_key = fields.Char("Tap Encryption Key", groups="base.group_system")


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

class PaymentTransaction(models.Model):
    _inherit = "payment.transaction"
    _description = "Payment Transaction"

    tap_charge_id = fields.Char("Tap Charge ID", readonly=True)



    def _handle_notification_data(self, provider, data):
        super()._handle_notification_data(provider, data)

        if provider != 'tap':
            return

        for tx in self:
            print("Handling Tap notification for transaction %s", tx.reference)
            print("Tap notification data: %s", data)

            tap_status = data.get('status')

            if tap_status == 'CAPTURED':
                tx._set_transaction_done()
                tx._log_payment_success()
            elif tap_status in ('FAILED', 'DECLINED'):
                tx._set_transaction_cancel()
                tx._log_payment_error("Payment failed or declined by Tap.")
            elif tap_status in ('INITIATED', 'IN_PROGRESS'):
                tx._set_transaction_pending()
            else:
                  print("Unhandled Tap status: %s", tap_status)







    # === COMPUTE METHODS === #

    # def _compute_feature_support_fields(self):
    #     """ Enable Tap-specific supported features. """
    #     super()._compute_feature_support_fields()
    #     self.filtered(lambda p: p.code == 'tap').update({
    #         'support_tokenization': True,
    #         'support_express_checkout': True,
    #         'support_manual_capture': 'partial',
    #         'support_refund': 'partial',
    #     })

    # # === CONSTRAINT METHODS === #

    # @api.constrains('state', 'code')
    # def _check_provider_state(self):
    #     """ Make sure Tap is only enabled in test or enabled mode. """
    #     for provider in self:
    #         if provider.code == 'tap' and provider.state not in ('enabled', 'test', 'disabled'):
    #             raise UserError(_("Invalid state for Tap Payments provider."))

    # # === DEFAULT PAYMENT METHODS === #

    # def _get_default_payment_method_codes(self):
    #     """ Default method codes for Tap (Credit Card, etc.). """
    #     default_codes = super()._get_default_payment_method_codes()
    #     if self.code == 'tap':
    #         return ['tap_card']  # You can define this in your data XML
    #     return default_codes
