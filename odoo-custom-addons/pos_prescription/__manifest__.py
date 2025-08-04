{
    'name': 'POS Prescription Management',
    'version': '18.0.1.0.0',
    'category': 'Point of Sale',
    'summary': 'Add prescription requirement for products in POS',
    'description': """
        This module adds a boolean field to products to indicate if a prescription is required.
        In the POS, it displays an icon for such products and prompts a wizard to attach a prescription document.
        The attached document is logged in the POS order note.
    """,
    'depends': ['point_of_sale'],
    'data': [
        'views/pos_prescription_wizard.xml',
        'views/pos_prescription_management.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'pos_prescription/static/src/js/pos_product_prescription.js',
            'pos_prescription/static/src/xml/PrescriptionWizardTemplate.xml',
            'pos_prescription/static/src/xml/popup.xml',
        ],
    },
    'installable': True,
    'auto_install': False,
}