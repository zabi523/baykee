# -*- coding: utf-8 -*-
{
    'name': "Update Sale Module Baykee",

    'summary': """
    Customize sale module
    """,

    'description': """
        -  Remove create and edit button from every field
    """,

    'author': "IT Vision Solutions",
    'website': "http://www.kknetworks.com.pk",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/18.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Sales',
    'version': '1.0',

    # any module necessary for this one to work correctly
    'depends': ['base', 'sale', 'account', 'analytic'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/views.xml',
        'views/crm_lead.xml',
        # 'report/reports.xml',
        # 'report/report_template.xml',
    ],
    'application': False,
    'installable': True,
    'license': 'LGPL-3',
}
