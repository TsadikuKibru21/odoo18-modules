{
    'name': 'POS Location Product Filter',
    'version': '18.0.1.0.0',
    'category': 'Point of Sale',
    'summary': 'Filter POS products based on selected stock location',
    'description': """
        This module adds a stock location field to POS configuration
        and loads only products available in the selected location
        during POS sessions.
    """,
    'depends': ['point_of_sale', 'stock'],
    'data': [
        'views/pos_config_views.xml',
    ],
  
    'installable': True,
    'auto_install': False,
}