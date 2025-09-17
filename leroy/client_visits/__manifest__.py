{
    'name': 'Salesman Live Location', 
    'version': '18.0.0.1', 
    'author': "Swati" ,
    'category': 'Category',
    'depends': ['base' , 'hr'] ,
    'data': [
            'security/security.xml',
          
            'security/ir.model.access.csv',
            'data/sequence.xml',
            'views/client_views.xml',
            'views/res_partner_views.xml',
            'views/template.xml',
            'views/res_users.xml',
            'views/res_config.xml',
            'views/visit_types.xml',
            ],

    'assets': {
    'web.assets_backend': [
        'client_visits/static/src/js/visit_card.js',
        'client_visits/static/src/xml/visit_card.xml',
        'https://unpkg.com/leaflet@1.9.3/dist/leaflet.css',
        'https://unpkg.com/leaflet@1.9.3/dist/leaflet.js',
    ],
},  
    'installable': True,
    'auto_install': False,  
    'license': 'LGPL-3',
}


