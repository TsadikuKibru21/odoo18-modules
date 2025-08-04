{
    'name': 'Custom POS Daily Sales Report',
    'version': '1.0',
    'category': 'Point of Sale',
    'summary': 'Adds fs_number categorization to POS daily sales report',
    'depends': ['point_of_sale'],
    'data': [
        'views/report_templates.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'custom_pos_daily_report/static/src/js/sale_details_button.js',
        ],
    },
    'installable': True,
    'auto_install': False,
}