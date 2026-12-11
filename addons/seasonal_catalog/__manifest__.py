{
    'name': 'Seasonal Catalog',
    'version': '18.0.1.0.0',
    'summary': 'Show new, in-season and stock status on the shop',
    'author': 'Timofei Barkovskii',
    'license': 'LGPL-3',
    'depends': ['stock', 'website_sale'],
    'data': [
        # The group must exist before the files that refer to it.
        'security/security.xml',
        'security/ir.model.access.csv',
        'wizard/set_season_views.xml',
        'views/product_views.xml',
        'views/website_templates.xml',
        'data/server_actions.xml',
    ],
    'demo': ['demo/products.xml'],
}
