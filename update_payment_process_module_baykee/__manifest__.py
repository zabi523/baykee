# -*- coding: utf-8 -*-
{
    'name': "Payment Process",
    'summary': "Custom module to manage Payment Process approvals",
    'description': """
        - Create fields: amount, purpose, division, payment mode, term, analytic account, status.
        - Multi-level approval workflow (HOD → Accounts → COO → CEO).
        - Reset, Reject, Cancel buttons for every stage.
        - Config menus for Division & Payment Mode (editable tree view).
        - Qweb PDF Report of Payment Process.
    """,
    'author': "Barak Ullah",
    'website': "http://www.kknetworks.com.pk",
    'category': 'Accounting',
    'version': '1.0',
    'depends': ['base', 'mail', 'account'],
    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/division.xml',
        'views/payment_mode.xml',
        'report/report.xml',
        'report/report_template.xml',
    ],
    'images': ['static/description/icon.png'],  # ✅ Odoo will use this on Apps dashboard
    'application': True,
    'installable': True,
}
