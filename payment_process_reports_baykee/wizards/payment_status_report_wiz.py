from odoo import fields, models, api
import datetime

class PaymentStatusReportWizard(models.TransientModel):
    _name = 'payment.status.wiz'
    _description = 'Payment Status Report Wizard'

    division_id = fields.Many2many('payment.division', string="Division")
    analytic_account_id = fields.Many2many('account.analytic.account', string="Analytic Account")
    state = fields.Selection(selection=[
        ('draft', 'Draft'),
        ('hod', 'HOD Approval'),
        ('manager', 'Accounts Approval'),
        ('coo', 'COO Approval'),
        ('ceo', 'CEO Approval'),
        ('approved', 'Approved'),
        ('cancel', 'Cancelled'),
        ('reject', 'Reject'),
    ], string='Status')
    payment_mode = fields.Many2many('payment.mode', string="Payment Mode")
    start_date = fields.Date(string='Start Date', default=datetime.date.today())
    end_date = fields.Date(string='End Date', default=datetime.date.today())