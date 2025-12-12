# -*- coding: utf-8 -*-
{
    'name': "Update Account Module Baykee",

    'summary': """
    Customize accounting module
    """,

    'description': """
        - Accounting (acocunt.move) state draft->coo approval->ceo approval->approved->posted with rights
    """,

    'author': "Samiullah",

    # for the full list
    'category': 'accounting',

    # any module necessary for this one to work correctly
    'depends': ['base', 'account', 'account_accountant', 'sale'],

    # always loaded
    'data': [
        'security/security.xml',

    ],
}
