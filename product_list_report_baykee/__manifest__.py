{
    'name': 'Product List Report',
    'version': '1.0',
    'author': 'S. M. Shahzaib',
    'company': 'IT Vision Solutions',
    'website': 'www.itvisionsolutions.com.pk',
    'category': 'Inventory',
    'summary': 'Product List Report under Inventory → Reporting',
    'depends': ['stock', 'product'],
    'data': [
        'report/product_list_template.xml',
        'report/product_list_report_action.xml',
        'views/menu_product_list_report.xml',
    ],
    'installable': True,
    'application': False,
}
