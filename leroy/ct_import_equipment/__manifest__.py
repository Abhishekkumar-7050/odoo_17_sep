# -*- coding: utf-8 -*-
{
    'name': 'ct_import_equipment',
    'summary': 'ct_import_equipment',
    'description': """Import Maintenance Equipment""",
    'category': 'Manufacturing/Maintenance',
    'author': 'CodeTrade India Pvt Ltd',
    'website': 'https://www.codetrade.io',
    'version': '18.0.0.1',
    'depends': ['maintenance','mrp_maintenance'],
    'data': [
        'security/ir.model.access.csv',
        'data/barcode_server_action.xml',
        'report/equipment_report.xml',
        'wizard/equipment_label_layout.xml',
        'views/maintenance_equipment_checklist_views.xml',
        'views/views.xml',
        'views/res_partner_views.xml',
    ],
}
