{
    'name': 'PEDS FS Printing Integration',
    'version': '18.0',
    'summary': 'Integrate Odoo with PEDS FS Printing API',
    'description': 'This module integrates Odoo with PEDS FS Printing API for fiscal invoice printing.',
    'author': 'Droga Consulting - Natnael Lemma',
    'depends': ['account','hr'],
    'data': [
        'views/account_move_view.xml',
        'views/hr_employee_views.xml',
    ],
    'installable': True,
    'application': False,
}