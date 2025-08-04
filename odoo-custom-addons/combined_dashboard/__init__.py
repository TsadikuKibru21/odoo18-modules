{
    'name': "Combined Dashboard",
    'version': '18.0',
    'author':"Tsadiku Kibru",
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
            'combined_dashboard/static/src/js/combined_dashboard.js',
        ],
    },
    'installable': True,
    'application': True,
}