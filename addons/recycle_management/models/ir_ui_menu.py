from odoo import models

class IrUiMenu(models.Model):
    _inherit = 'ir.ui.menu'

    def _visible_menu_ids(self, debug=False):
        visible_ids = super()._visible_menu_ids(debug)

        purchase_menu_xml_ids = [
            'purchase.menu_purchase_supplier',
            'purchase.menu_purchase_products',
            'purchase.menu_purchase_report',
            'purchase.menu_purchase_rfq',
            'purchase_requisition.menu_purchase_requisition_pro_mgt',
            'purchase.menu_purchase_requisition_pro_mgt',
        ]
        hidden_ids = {
            self.env.ref(xml_id).sudo().id
            for xml_id in purchase_menu_xml_ids
            if self.env.ref(xml_id, raise_if_not_found=False)
        }
        return visible_ids - hidden_ids
