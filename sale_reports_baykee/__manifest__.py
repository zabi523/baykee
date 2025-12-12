# -*- coding: utf-8 -*-
{
    'name': "Sale Reports Baykee",

    'summary': """
        This Module can be Create the Report of Sales""",

    'description': """
    """,

    'author': "IT Vision Solutions",
    'website': "www.itvisionsolutions.com.pk",
    'category': 'Sales',

    'version': '1.0',

    'depends': ['base', 'sale'],

    'data': [
        'security/ir.model.access.csv',
        'report/report.xml',
        'report/item_wise_sale_report_template.xml',
        'report/sale_person_wise_sale_report_template.xml',
        'report/customer_wise_sale_report_template.xml',
        #'report/age_receivable_report_template.xml',
        'wizard/item_wise_sale_report.xml',
        'wizard/sale_person_wise_sale_report.xml',
        'wizard/customer_wise_sale_report.xml',
    ],
}
