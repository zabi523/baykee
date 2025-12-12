# -*- coding: utf-8 -*-
from odoo import models, fields, api


class BaykeeEmployeeShifts(models.Model):
    _name = 'baykee.employee.shift'
    _description = 'Employee Shifts'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char('Name', required=True, tracking=True)
    employee_shift = fields.Many2one(
        'baykee.employee.shift', string='Shift',
        help='Shift assigned to this employee'
    )

    shift_type = fields.Selection([
        ('Morning', 'Morning'),
        ('Evening', 'Evening'),
        ('Night', 'Night'),
        ('Gazette Morning', 'Gazette Morning'),
        ('Gazette Night', 'Gazette Night'),
    ], string="Shift Type", required=True, tracking=True)

    shift_start = fields.Float('Shift Start', required=True, tracking=True)
    shift_duration = fields.Float('Shift Duration', default=9, tracking=True)
    margin = fields.Float('Margin', default=1.0, tracking=True)

    # Auto computed
    shift_end = fields.Float('Shift End', compute='compute_shift_values', store=True)
    present_end = fields.Float('Present End', compute='compute_shift_values', store=True)

    # Manual (defined per shift)
    late_end = fields.Float('Late End', tracking=True)
    short_leave = fields.Float('Short Leave', tracking=True)
    half_leave = fields.Float('Half Leave', tracking=True)

    state = fields.Selection([
        ('draft', 'Draft'),
        ('approved', 'Approved'),
        ('cancel', 'Cancel'),
        ('rejected', 'Rejected')
    ], default='draft', tracking=True)

    def action_approved(self):
        self.state = 'approved'

    def action_cancel(self):
        self.state = 'cancel'

    def action_reject(self):
        self.state = 'rejected'

    def action_draft(self):
        self.state = 'draft'

    @api.depends('shift_start', 'shift_duration', 'margin')
    def compute_shift_values(self):
        for rec in self:
            rec.present_end = rec.shift_start + rec.margin if rec.shift_start else 0
            rec.shift_end = rec.shift_start + rec.shift_duration
            if rec.shift_end >= 24:
                rec.shift_end -= 24
