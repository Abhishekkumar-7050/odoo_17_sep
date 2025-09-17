{
    'name': 'Cam Energy Website',
    'version': '18.0.0.1',
    'summary': 'Module to manage Cam Energy website',
    'author': 'Codetrade.io',
    'depends': ['website','purchase','sale','payment','website_sale'],
    'website': 'https://www.codetrade.io/',
    'category': "website",
    'data': [
        #data
        "data/payment_provider_data.xml",
        # header
        "views/hompage/custom_homepage_view.xml",
        "views/navbar/navbar.xml",
        
        # footer
        'views/footer/footer.xml',

        # inherited
        "views/inherited/main.xml",
        "views/inherited/templates.xml",

    ],
    'assets': {
        'web.assets_frontend': [
            'cam_website/static/src/scss/cam_main_page.scss',
            'cam_website/static/src/scss/navbar.scss',
            'cam_website/static/src/scss/cam_footer_page.scss',
            'cam_website/static/src/js/quotation.js',
        ],
    },
    'installable': True,
    'license': 'LGPL-3',
}
