from odoo import models, fields, api

class CheckList(models.Model):
    _name = "maintenance.equipment.checklist"
    _description = "Equipment Check List"
    _rec_name = "name"

    name = fields.Char()

class MaintenanceEquipmentCheckListConfiguration(models.Model):
    _name = "maintenance.equipment.checklist.configuration"
    _description = "Equipment Check List Configuration"
    _rec_name = "equipment_id"

    equipment_id = fields.Many2one("maintenance.equipment")
    checklist_ids = fields.Many2many("maintenance.equipment.checklist", "equipment_checklist_rel7", "config_id", "checklist_id",string = "Check List")


    def generate_checklist_lines(self):
        ChecklistLine = self.env['maintenance.equipment.checklist.line']
        for config in self:
            if not config.equipment_id:
                continue

            for checklist in config.checklist_ids:
                exists = ChecklistLine.search([
                    ('equipment_id', '=', config.equipment_id.id),
                    ('checklist_id', '=', checklist.id)
                ], limit=1)

                if not exists:
                    ChecklistLine.create({
                        'equipment_id': config.equipment_id.id,
                        'checklist_id': checklist.id,
                        'is_checked': False
                    })

    @api.model
    def create(self, vals_list):
        records = super().create(vals_list)
        records.generate_checklist_lines()
        return records

    def write(self, vals):
        res = super().write(vals)
        ChecklistLine = self.env['maintenance.equipment.checklist.line']

        for config in self:
            if not config.equipment_id:
                continue

            existing_lines = ChecklistLine.search([
                ('equipment_id', '=', config.equipment_id.id)
            ])
            for line in existing_lines:
                if line.checklist_id not in config.checklist_ids:
                    line.unlink()

        self.generate_checklist_lines()
        return res

    def unlink(self):
        ChecklistLine = self.env['maintenance.equipment.checklist.line']
        for config in self:
            ChecklistLine.search([
                ('equipment_id', '=', config.equipment_id.id),
                ('checklist_id', 'in', config.checklist_ids.ids)
            ]).unlink()
        return super().unlink()

class MaintenanceEquipmentChecklistLine(models.Model):
    _name = "maintenance.equipment.checklist.line"
    _description = "Checklist Line per Equipment"

    equipment_id = fields.Many2one("maintenance.equipment", required=True, string="Equipment Id")
    checklist_id = fields.Many2one("maintenance.equipment.checklist", required=True, string="Checklist Id")
    is_checked = fields.Boolean(string="Checked", default=False)
