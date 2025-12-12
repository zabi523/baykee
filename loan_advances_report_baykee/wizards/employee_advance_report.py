from odoo import models, fields, api, _
from datetime import datetime


class AdvanceAgainstSalaryWizard(models.TransientModel):
    _name = 'advance.against.salary.wizard'
    _description = 'Advance Against Salary Report Wizard'

    month = fields.Selection([
        ('1', "January"),
        ('2', "February"),
        ('3', "March"),
        ('4', "April"),
        ('5', "May"),
        ('6', "June"),
        ('7', "July"),
        ('8', "August"),
        ('9', "September"),
        ('10', "October"),
        ('11', "November"),
        ('12', "December"),
    ], string="Month", required=True)

    @api.model
    def year_selection(self):
        year = 2018
        year_list = []
        while year != 2090:
            year_list.append((str(year), str(year)))
            year += 1
        return year_list

    year = fields.Selection(selection=year_selection, string="Year", default=str(datetime.now().year), required=True)
    department_id = fields.Many2one('hr.department', string="Division")

    # loan_employee_wizard.py
    def print_report(self):
        """
        Generate the advance salary report
        """
        data = {
            'month': self.month,
            'year': self.year,
            'department_id': self.department_id.id,
        }
        return self.env.ref('loan_advances_report_baykee.action_advance_salary_report').report_action(self, data=data)
