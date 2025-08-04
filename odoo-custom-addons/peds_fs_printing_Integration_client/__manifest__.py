{
    'name': 'PEDS FS Printing Integration client',
    'version': '1.0',
    'summary': 'Integrate Odoo with PEDS FS Printing API client',
    'description': 'This module integrates Odoo with PEDS FS Printing API for fiscal invoice printing.',
    'author': 'Droga Consulting - Natnael Lemma',
    'depends': ['account', 'web','base'],
    'category': 'Accounting',
    'data': [
        'views/account_move_view.xml',
        'views/hr_employee_views.xml',
        'views/res_config_settings.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'peds_fs_printing_Integration_client/static/src/xml/fiscal_printer_templates.xml',
            'peds_fs_printing_Integration_client/static/src/js/fiscal_printer.js',
        ],
    },
    
    'installable': True,
    'auto_install': False,
}