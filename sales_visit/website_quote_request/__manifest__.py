# -*- coding: utf-8 -*-
{
    'name': "Website Product Quote Request",
    'version': '18.0.1.0.0',
    'summary': """Replaces 'Add to Cart' with a link to a quote request form page.""",
    'description': """
        This module enhances the Odoo Website Shop and Slides applications.
        It replaces the standard 'Add to Cart' button with an 'Add to Quote' button.
        Clicking the button redirects the user to a dedicated form page.
        Submitting the form creates a new lead in the CRM application.
    """,
    'author': "Your Name",
    'website': "https://www.yourcompany.com",
    'category': 'Website',
    'depends': [
        'website_sale', 
        'crm',
        'payment',

    ],
    'data': [
        # 'data/payment_method.xml',
        'data/payment_provider_data.xml',
        'views/templates.xml',
       
    ],
    'assets': {
        'web.assets_frontend': [
            'website_quote_request/static/src/js/quotation.js'

        ]
    },
    
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}