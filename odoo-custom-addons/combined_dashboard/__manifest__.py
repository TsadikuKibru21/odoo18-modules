{
    'name': "Combined Dashboard",
    'version': '1.0',
    'category': 'Dashboard',
    'summary': 'Consolidated Sales, Purchase, and Inventory Dashboard',
    'description': """
        A single scrollable dashboard displaying Sales, Purchase, and Inventory data
        with global filters for start date, end date, and company selection.
    """,
    'depends': ['base', 'web', 'sale', 'purchase', 'stock'],
    'data': [
        'views/combined_dashboard.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'combined_dashboard/static/src/js/chart_renderer.js',
            'combined_dashboard/static/src/xml/chart_renderer.xml',
            'combined_dashboard/static/src/js/combined_dashboard.js',
            'combined_dashboard/static/src/xml/combined_dashboard.xml',

        ],
    },
    'installable': True,
    'application': True,
}