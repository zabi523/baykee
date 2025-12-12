from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    machine_id = fields.Char(string='Machine ID')

    employee_shift = fields.Many2one(
        'baykee.employee.shift',
        string="Employee Shift"
    )

    rest_days = fields.Many2many('days.week', string='Rest Days')
    employee_id = fields.Char(string="Employee ID ")
    current_shiftatt_date = fields.Date('Date', tracking=True)


class DaysOfWeek(models.Model):
    _name = 'days.week'

    name = fields.Char('Name')
