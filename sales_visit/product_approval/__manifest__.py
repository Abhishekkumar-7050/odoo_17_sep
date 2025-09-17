# -*- coding: utf-8 -*-
{
    'name': "Product Approval",

    'summary': """
        This module allows for product approval by a product manager.""",

    'description': """
        This module introduces a product approval workflow. Products must be approved by a product manager before they can be used in other Odoo modules like Sales, Purchase, and Inventory.
    """,

    'author': "Your Name",
    'website': "https://www.yourcompany.com",

    'category': 'Inventory',
    'version': '1.0',

    'depends': ['base', 'sale', 'purchase', 'stock','sales_team'],

    'data': [
        'security/product_approval_groups.xml',
        # 'security/ir.model.access.csv',
        'views/product_template_views.xml',
    ],
}