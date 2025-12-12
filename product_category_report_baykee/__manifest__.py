{
    'name': 'Product Category Report Baykee',
    'version': '1.0',
    "author": "S. M. Shahzaib",
    "company": "IT Vision Solutions",
    "website": "www.itvisionsolutions.com.pk",
    'category': 'Inventory',
    'summary': 'Print hierarchical product category list',
    'depends': ['stock', 'product'],
    'data': [
        'report/product_category_report_action.xml',
        'views/product_category_menu.xml',
        'report/product_category_report_template.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
