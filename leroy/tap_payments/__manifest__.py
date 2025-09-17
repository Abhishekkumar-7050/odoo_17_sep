{
    'name': 'Tap Payment Provider',
    'version': '1.0',
    'depends': ['payment'],
    'data': [
        'views/tap_view.xml',
        'views/payment_provider_template.xml',

        'data/payment_method_data.xml',
        'data/payment_provider_data.xml',  
       
    ],
    'assets': {
        'web.assets_backend': [
            # 'tap_payments/static/img/payment_tap_16.png',
          ],
        'web.assets_frontend': [
            # 'tap_payments/static/src/js/tap_form.js',
          ],

    },
    'installable': True,
    'application': False,
    'post_init_hook': 'post_init_hook',
    'uninstall_hook': 'uninstall_hook',

}
