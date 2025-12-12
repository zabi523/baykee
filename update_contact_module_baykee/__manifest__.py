# -*- coding: utf-8 -*-
{
    'name': "Update Contact Module Baykee",

    'summary': """
        Contact Module Customizations for Baykee""",

    'description': """
        Contact Module Customizations for Baykee
    """,

    'author': "M Samiullah",
    'website': "",

    'category': 'Contacts',
    'version': '1.0',

    # any module necessary for this one to work correctly
    'depends': ['base', 'contacts'],

    # always loaded
    'data': [
        'views/res_partner_view.xml',
    ],
}
