{
    'name': 'Sale Visit',
    'version': '1.0',
    'summary': 'Manage Sales Visits with Location Tracking',
    'description': """
        This module helps companies to manage their sales team visits.
        Features:
        - Define visit types
        - Schedule and track sales visits
        - Check-in / Check-out with GPS location
        - Compliance checks
        - Live tracking of salesmen
    """,
    'author': 'Your Name',
    'category': 'Sales',
    'website': 'https://yourcompany.com',
    'depends': [
        'base',
        'contacts',
        'sale',
        'web',
        'web_map',
    ],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/menus.xml',
        # 'views/client_visit.xml',
        # 'views/sale_visit_views.xml',
        'data/visit_sequences.xml',
        'views/sale_visit_type_views.xml',
        'views/res_partner_views.xml',
        'views/res_config_settings.xml',
        'views/res_users_views.xml',
        'views/visit_view.xml',
        # 'data/visit_type_data.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'sale_visit/static/src/js/loadmap.js',
            'sale_visit/static/src/js/client_visit.js',
            'sale_visit/static/src/xml/client_visit_template.xml',
            'sale_visit/static/src/xml/salespperson_location.xml',
            'sale_visit/static/src/js/salesperson_location.js',
            
            # 'sale_visit/static/src/css/style.css',
        ],
    },
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}

