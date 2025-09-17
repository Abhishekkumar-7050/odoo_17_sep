# -*- coding: utf--8 -*-
import logging  # Yeh import add karein
from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__) # Yeh logger add karein

class SaleVisitController(http.Controller):

    @http.route('/sale_visit/get_max_distance', type='http', auth='public', csrf=False, methods =['POST'])
    def get_max_distance(self):
        # Ek log message add karein
        _logger.info(">>>>>> get_max_distance CONTROLLER CALLED! <<<<<<")

        """ Settings se maximum allowed distance fetch karke frontend ko deta hai """
        max_dist_str = request.env['ir.config_parameter'].sudo().get_param('client_visits.maximum_allowed_distance_miles', '1.0')
        return max_dist_str
    




    # @http.route('/test', type='http', auth='public', csrf=False, methods=['GET'])
    # def get_order_history(self):
    #     return json.dumps({
    #         "message": " hitted"
    #     })
    
    