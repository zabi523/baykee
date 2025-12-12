from odoo import api, fields, models, _


class SalePersonWiseSaleReport(models.TransientModel):
    _name = 'sale.person.wise.sale.report'
    _description = 'Sale Person Wise Sale Report Wizard'

    start_date = fields.Date(string='Start Date', required=True, default=fields.Date.context_today)
    end_date = fields.Date(string='End Date', required=True, default=fields.Date.context_today)

    # report_type = fields.Selection([
    #     ('sale_person', 'Sale Person'),
    #     ('sale_team', 'Sale Team'),
    #     ('sale_project', 'Sale Project'),
    #     ('sale_division', 'Sale Division'),
    # ], string='Report Type', required=True, default='sale_person')

    # Many2many fields with explicit relation table names
    # sale_person_ids = fields.Many2many(
    #     'res.users',
    #     'sale_person_wise_report_users_rel',
    #     'report_id', 'user_id',
    #     string='Sale Person'
    # )
    #
    # sale_team_ids = fields.Many2many(
    #     'crm.team',
    #     'sale_person_wise_report_teams_rel',
    #     'report_id', 'team_id',
    #     string='Sale Team'
    # )
    #
    # analytic_account_ids = fields.Many2many(
    #     'account.analytic.account',
    #     'sale_person_wise_report_analytic_accounts_rel',
    #     'report_id', 'account_id',
    #     string='Analytic Account'
    # )
    #
    # analytic_tag_ids = fields.Many2many(
    #     'account.analytic.tag',
    #     'sale_person_wise_report_analytic_tags_rel',
    #     'report_id', 'tag_id',
    #     string='Analytic Tags'
    # )

    # def action_sale_person_wise_sale_template(self):
    #     return {
    #         'type': 'ir.actions.act_url',
    #         'url': '/web',
    #         'target': 'self',
    #     }
