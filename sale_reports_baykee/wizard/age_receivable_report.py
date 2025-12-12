from odoo import fields, models
from datetime import date


class AgeReceivableReport(models.TransientModel):
    _name = 'age.receivable.report'
    _description = "Age Receivable Report"

    date = fields.Date(
        string="Date",
        default=lambda self: date.today(),
        required=True
    )
    partner_id = fields.Many2many(
        'res.partner',
        string="Partners"
    )
    analytic_precision = fields.Integer(
        string="Analytic Precision",
        default=2,
        help="Dummy field to avoid KeyError if old views reference it."
    )
    analytic_account_id = fields.Many2many(
        'account.analytic.account',
        string="Analytic Accounts"
    )
    analytic_distribution = fields.Json(string="Analytic Distribution", store=False)

    def action_export_pdf(self):
        return self.env.ref('age_receivable_report.action_age_receivable_template').report_action(self)
