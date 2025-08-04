{
    "name": "Fedelity forex customzition base",
    "summary": "The core module for customization Fedelity",
    "version": "0.1",
    "category": "Sale",
    "author": "Amen Mesfin",
    "license": "LGPL-3",
    "development_status": "Production/Stable",
    "depends": [
        'base','sale','account','product','stock'
    ],

    "application": False,
    "installable": True,
    "data": [
          'security/ir.model.access.csv',
          'data/product.xml',
          'view/product.xml',
          'view/sales_view.xml',
          'view/res_partner.xml',
          'view/journal.xml',
          'view/pettey_cash_transfer.xml',
          'view/product_price_list.xml',
    ],

}
