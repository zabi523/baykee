from odoo import api, fields, models, _
from datetime import datetime
from dateutil.relativedelta import relativedelta


class SalePersonWiseSaleReport(models.TransientModel):
    _name = 'sale.person.wise.sale.report'
    _description = "Sale Person Wise Sale Report Wizard"

    start_date = fields.Date(string="Start Date", default=lambda self: datetime.today().replace(day=1))
    end_date = fields.Date(string="End Date", default=lambda self: self._default_end_date())
    report_type = fields.Selection([
        ('sale_person', "Sale Person Wise"),
        ('sale_team', "Sale Team Wise"),
        ('sale_division', "Sale Division Wise"),
        ('sale_project', "Sale Project Wise"),
    ], string="Report Type", default='sale_person', required=True)

    sale_person = fields.Many2many('res.users', string="Salesperson")
    sale_team = fields.Many2many('crm.team', string="Sales Team")
    analytic_account_id = fields.Many2many('account.analytic.account', string="Analytic Account")
    # analytic_tag_id = fields.Many2many('account.analytic.tag', string="Analytic Tags")

    @api.model
    def _default_end_date(self):
        first_day = datetime.today().replace(day=1)
        last_day = first_day + relativedelta(months=1, days=-1)
        return last_day.date()

    def action_generate_report(self):
        """Trigger the QWeb PDF report"""
        return self.env.ref('sale_reports_baykee.action_sale_person_wise_sale_template').report_action(self)
