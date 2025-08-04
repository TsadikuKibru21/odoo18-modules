{
    'name': 'PEDS Pos Integration',
    'version': '18.0',
    'summary': 'Integrate Odoo with PEDS FS Printing API',
    'description': 'This module integrates Odoo with PEDS FS Printing API for fiscal invoice printing.',
    'author': 'Tsadiku Kibru',
    'depends': ['point_of_sale','base'],
    'category': 'Point Of Sale',
    # 'data': [
    #     'views/account_move_view.xml',
    #     'views/hr_employee_views.xml',
    #     'views/res_config_settings.xml',
    # ],
    'assets': {
        'web.assets_backend': [
            'peds_pos_integration/static/src/xml/fiscal_printer_templates.xml',
            'peds_pos_integration/static/src/js/fiscal_printer.js',
        ],
    },
    
    'installable': True,
    'auto_install': False,
}