{
    'name': "Target Pharmacy Point Of Sale Customization",
    'version': '18.0.1.0.0',
    'category': 'Point of Sale',
    'summary': 'Target Pharmacy Point Of Sale Customization"',
    'description': "This module enables the management of Fs number on pos and give seqences",
    'company': 'Getass trading',
    'depends': ['point_of_sale'],
    'data': [
        'views/pos_order_views.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'target_pos_customization/static/src/xml/fs_popup_template.xml',
            'target_pos_customization/static/src/js/fs_popup.js',
            'target_pos_customization/static/src/xml/fs_template.xml',
            'target_pos_customization/static/src/js/fs.js',
            'target_pos_customization/static/src/js/popup.js',
            'target_pos_customization/static/src/css/fs_form.css',
        ]
    },
    'license': 'AGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
