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
        'report/equipment_barcode_label_report.xml',
        'report/report.xml',
        'wizard/equipment_barcode_label_wizard_view.xml',
        'data/barcode_server_action.xml',
        'views/maintenance_equipment_checklist_views.xml',
        'views/views.xml',
        'views/seacrch_contact.xml',
    ],
    'assets': {
    'web.assets_backend': [
        # 'ct_import_equipment/static/src/js/default_groupby_equipment.js',
    ],
},

}
