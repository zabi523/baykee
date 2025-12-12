# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from datetime import datetime
from dateutil.relativedelta import relativedelta
from odoo.exceptions import ValidationError, UserError


class HrAdvanceLoan(models.Model):
    _name = 'hr.advance.loan'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = "Advance Loan Request"

    @api.model
    def default_get(self, field_list):
        result = super(HrAdvanceLoan, self).default_get(field_list)
        if result.get('user_id'):
            ts_user_id = result['user_id']
        else:
            ts_user_id = self.env.context.get('user_id', self.env.user.id)
        result['employee_id'] = self.env['hr.employee'].search([('user_id', '=', ts_user_id)], limit=1).id
        return result

    def _compute_loan_amount(self):
        total_paid = 0.0
        for loan in self:
            for line in loan.loan_lines:
                if line.paid:
                    total_paid += line.amount
            balance_amount = loan.loan_amount - total_paid
            loan.total_amount = loan.loan_amount
            loan.balance_amount = balance_amount
            loan.total_paid_amount = total_paid

    name = fields.Char(string="Loan Name", required=True, copy=False, readonly=True,
                       index=True, default=lambda self: _('New'))
    date = fields.Date(string="Date", default=fields.Date.today(), readonly=False, help="Date")
    employee_id = fields.Many2one('hr.employee', string="Employee", required=True, help="Employee", store=True)
    department_id = fields.Many2one('hr.department', related="employee_id.department_id", readonly=True,
                                    string="Department", help="Employee")
    installment = fields.Integer(string="No Of Installments", default=1, help="Number of installments")
    payment_date = fields.Date(string="Payment Start Date", required=True,
                               default=fields.Date.today().replace(day=1) + relativedelta(months=1),
                               help="Date of the payment")
    loan_lines = fields.One2many('hr.advance.loan.line', 'loan_id', string="Loan Line", index=True)
    company_id = fields.Many2one('res.company', 'Company', readonly=True, help="Company",
                                 default=lambda self: self.env.user.company_id,
                                 states={'draft': [('readonly', False)]})
    currency_id = fields.Many2one('res.currency', string='Currency', required=True, help="Currency",
                                  default=lambda self: self.env.user.company_id.currency_id)
    job_position = fields.Many2one('hr.job', related="employee_id.job_id", readonly=True, string="Job Position",
                                   help="Job position")

    # Remove required=True from both fields
    loan_amount = fields.Float(string="Loan Amount", help="Loan amount")
    adv_sal_amount = fields.Float(string="Advance Salary Amount", help="Advance Salary Amount")

    total_amount = fields.Float(string="Total Amount", store=True, readonly=True, compute='_compute_loan_amount',
                                help="Total loan amount")
    balance_amount = fields.Float(string="Balance Amount", store=True, compute='_compute_loan_amount',
                                  help="Balance amount")
    total_paid_amount = fields.Float(string="Total Paid Amount", store=True, compute='_compute_loan_amount',
                                     help="Total paid amount")

    # MONTH AUR YEAR FIELDS TEMPORARILY REMOVE KAREIN
    # month = fields.Char(string="Month", help="Month")
    # year = fields.Char(string="Year", help="Year")

    advance_paid = fields.Boolean(string="Paid", help="Paid")
    current_user = fields.Many2one('res.users', 'Requested By', default=lambda self: self.env.user)
    approved_user = fields.Many2one('res.users', 'Approved By')

    type = fields.Selection([
        ('ad_sal', "Advance Salary"),
        ('loan', "Loan"),
    ], string="Type", store=True, default='loan')

    state = fields.Selection([
        ('draft', 'Draft'),
        ('waiting_approval_1', 'Submitted'),
        ('approve', 'Approved'),
        ('refuse', 'Refused'),
        ('cancel', 'Canceled'),
    ], string="State", default='draft', tracking=True, copy=False)

    @api.constrains('type', 'loan_amount', 'adv_sal_amount')
    def _check_amounts(self):
        for record in self:
            if record.type == 'loan' and not record.loan_amount:
                raise ValidationError(_("Loan Amount is required for Loan type"))
            if record.type == 'ad_sal' and not record.adv_sal_amount:
                raise ValidationError(_("Advance Salary Amount is required for Advance Salary type"))

    # @api.onchange('payment_date') - TEMPORARILY COMMENT OUT
    # def _onchange_payment_date(self):
    #     """Update month and year when payment date changes"""
    #     if self.payment_date:
    #         self.month = str(self.payment_date.month)
    #         self.year = str(self.payment_date.year)

    @api.model
    def create(self, vals):
        if vals.get('name', _('New')) == _('New'):
            if vals.get('type') == 'loan':
                vals['name'] = self.env['ir.sequence'].next_by_code('hr.advance.loan.seq') or _('New')
            elif vals.get('type') == 'ad_sal':
                vals['name'] = self.env['ir.sequence'].next_by_code('hr.advance.salary.seq') or _('New')

        # MONTH AUR YEAR SET KARNA TEMPORARILY COMMENT OUT
        # Set month and year from payment_date
        # if vals.get('payment_date'):
        #     payment_date = fields.Date.from_string(vals['payment_date'])
        #     vals['month'] = str(payment_date.month)
        #     vals['year'] = str(payment_date.year)

        return super(HrAdvanceLoan, self).create(vals)

    def write(self, vals):
        # MONTH AUR YEAR SET KARNA TEMPORARILY COMMENT OUT
        # Set month and year from payment_date if payment_date is updated
        # if vals.get('payment_date'):
        #     payment_date = fields.Date.from_string(vals['payment_date'])
        #     vals['month'] = str(payment_date.month)
        #     vals['year'] = str(payment_date.year)
        return super(HrAdvanceLoan, self).write(vals)

    def compute_installment(self):
        """This automatically create the installment the employee need to pay to
        company based on payment start date and the no of installments.
        """
        for loan in self:
            loan.loan_lines.unlink()
            date_start = loan.payment_date
            amount = loan.loan_amount / loan.installment
            for i in range(1, loan.installment + 1):
                self.env['hr.advance.loan.line'].create({
                    'date': date_start,
                    'amount': amount,
                    'employee_id': loan.employee_id.id,
                    'loan_id': loan.id
                })
                # Calculate next month
                next_month = date_start.month + 1
                next_year = date_start.year
                if next_month > 12:
                    next_month = 1
                    next_year += 1
                date_start = date_start.replace(month=next_month, year=next_year)
        return True

    def action_refuse(self):
        return self.write({'state': 'refuse'})

    def reset_to_draft(self):
        return self.write({'state': 'draft'})

    def action_submit(self):
        search_contract = self.env['hr.contract'].search(
            [('employee_id', '=', self.employee_id.id), ('state', '=', 'open')])
        if search_contract:
            self.write({'state': 'waiting_approval_1'})
        else:
            raise UserError(_('No Contract Found for this Employee'))

    def action_cancel(self):
        self.write({'state': 'cancel'})

    def action_approve(self):
        for data in self:
            if not data.loan_lines and data.type == 'loan':
                raise ValidationError(_("Please Compute installment"))
            else:
                self.write({'state': 'approve', 'approved_user': self.env.user.id})

    def unlink(self):
        for loan in self:
            if loan.state not in ('draft', 'refuse'):
                raise UserError(
                    'You cannot delete a loan which is not in draft or cancelled state')
        return super(HrAdvanceLoan, self).unlink()

    def _get_report_loan_advance_base_filename(self):
        return self._get_loan_advances_display_name()

    def _get_loan_advances_display_name(self, show_ref=False):
        self.ensure_one()
        name = ''
        name += {
            'loan': _('Loan Application Form'),
            'ad_sal': _('Advance Salary Application Form'),
        }[self.type]
        name += ' '
        return name


class HrAdvanceLoanLine(models.Model):
    _name = "hr.advance.loan.line"
    _description = "Loan Installment Line"

    date = fields.Date(string="Payment Date", required=True, help="Date of the payment")
    employee_id = fields.Many2one('hr.employee', string="Employee", help="Employee")

    # MONTH AUR YEAR FIELDS TEMPORARILY REMOVE KAREIN
    month = fields.Char(string="Month", help="Month")
    year = fields.Char(string="Year", help="Year")

    amount = fields.Float(string="Amount", required=True, help="Amount")
    paid = fields.Boolean(string="Paid", help="Paid")
    loan_id = fields.Many2one('hr.advance.loan', string="Loan", required=True, ondelete='cascade', help="Loan")
    payslip_id = fields.Many2one('hr.payslip', string="Payslip", help="Payslip")

    # @api.onchange('date') - TEMPORARILY COMMENT OUT
    # def _onchange_date(self):
    #     """Update month and year when date changes"""
    #     if self.date:
    #         self.month = str(self.date.month)
    #         self.year = str(self.date.year)


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    def _compute_employee_loans(self):
        """This compute the loan amount and total loans count of an employee."""
        for employee in self:
            employee.loan_count = self.env['hr.advance.loan'].search_count([
                ('employee_id', '=', employee.id),
                ('type', '=', 'loan')
            ])

    def _compute_employee_advance(self):
        """This compute the advance count of an employee."""
        for employee in self:
            employee.advance_count = self.env['hr.advance.loan'].search_count([
                ('employee_id', '=', employee.id),
                ('type', '=', 'ad_sal')
            ])

    loan_count = fields.Integer(string="Loan Count", compute='_compute_employee_loans')
    advance_count = fields.Integer(string="Advance Count", compute='_compute_employee_advance')
