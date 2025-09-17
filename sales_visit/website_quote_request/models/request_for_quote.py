import logging
# import requests
from odoo.exceptions import ValidationError
from odoo import models, fields

# logger = logging.getLogger(_name)

class PaymentProviderSquare(models.Model):
    _inherit = 'payment.provider'

    code = fields.Selection(selection_add=[('rqt', 'rqt')], ondelete={'rqt': 'set default'})
