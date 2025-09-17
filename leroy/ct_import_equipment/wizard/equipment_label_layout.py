from odoo import models, fields
from odoo.exceptions import UserError

class EquipmentBarcodeWizard(models.TransientModel):
    _name = 'equipment.barcode.wizard'
    _description = 'Generate Equipment Barcode'

    print_format = fields.Selection([
        ('2x7x', '2 x 7'),
        ('4x7x', '4 x 7'),
        ('4x12', '4 x 12')], string="Format", default='2x7x', required=True)

    equipment_ids = fields.Many2many('maintenance.equipment', string="Equipment", required=True)

    def action_confirm_generate_barcode(self):
        self.ensure_one()
        report_map = {
            '2x7x': 'ct_import_equipment.report_equipment_label_2x7_report',
            '4x7x': 'ct_import_equipment.report_equipment_label_4x7_report',
            '4x12': 'ct_import_equipment.report_equipment_label_4x12_report',
        }

        report_xml_id = report_map.get(self.print_format)
        if not report_xml_id:
            raise UserError("Invalid print format selected.")

        return self.env.ref(report_xml_id).report_action(self.equipment_ids)
