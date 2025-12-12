# -*- coding: utf-8 -*-
from odoo import models, fields, api
from datetime import datetime, date, timedelta
import pytz
import logging
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)


class AttendanceReportForm(models.Model):
    _inherit = 'hr.attendance'

    # ----------------------------------------------------------------------------------------------------
    # DEFAULTS
    # ----------------------------------------------------------------------------------------------------
    def _default_employee(self):
        return self.env.user.employee_id

    # ----------------------------------------------------------------------------------------------------
    # FIELDS
    # ----------------------------------------------------------------------------------------------------
    employee_id = fields.Many2one(
        'hr.employee',
        string="Employee",
        default=_default_employee,
        tracking=True,
        ondelete='cascade',
        index=True
    )

    is_absent = fields.Char(string="Absent")

    employee_code = fields.Char(
        related='employee_id.machine_id',
        string='Employee Code',
        tracking=True,
        store=True
    )

    # NEW SHIFT (RELATED)
    new_shift = fields.Many2one(
        'baykee.employee.shift',
        string='New Shift Time',
        related='employee_id.employee_shift',
        store=True,
        readonly=False
    )

    # STATUS FIELDS
    status = fields.Selection([
        ('PresentOnTime', 'Present'),
        ('LateArrival', 'Late Arrival'),
        ('ShortLeave', 'Short Leave'),
        ('HalfLeave', 'Half Leave'),
        ('RestDay', 'Rest Day'),
        ('PaidLeave', 'Paid Leave'),
        ('UnpaidLeave', 'Unpaid Leave'),
        ('Absent', 'Absent'),
    ], string='Check In Status', store=True, tracking=True, compute='_compute_shift_status', readonly=False)

    out_status = fields.Selection([
        ('PresentOnTime', 'Present'),
        ('EarlyDeparture', 'Early Departure'),
        ('ShortLeave', 'Short Leave'),
        ('HalfLeave', 'Half Leave'),
        ('RestDay', 'Rest Day'),
        ('PaidLeave', 'Paid Leave'),
        ('UnpaidLeave', 'Unpaid Leave'),
        ('Absent', 'Absent'),
    ], string='Check Out Status', store=True, tracking=True, compute='_compute_shift_status', readonly=False)

    # Late time fields - HOURS FORMAT
    late_time = fields.Char(string='Late Check In (Hours)', tracking=True, compute='_compute_shift_status', store=True,
                            readonly=False)
    out_late_time = fields.Char(string='Early Check Out (Hours)', tracking=True, compute='_compute_shift_status',
                                store=True, readonly=False)

    current_shiftatt_date = fields.Date('Date', tracking=True, readonly=False)

    # ----------------------------------------------------------------------------------------------------
    # COMPUTE WORKED HOURS
    # ----------------------------------------------------------------------------------------------------
    @api.depends('check_in', 'check_out')
    def _compute_worked_hours(self):
        for rec in self:
            if rec.check_in and rec.check_out:
                delta = rec.check_out - rec.check_in
                rec.worked_hours = delta.total_seconds() / 3600
            else:
                rec.worked_hours = 0

    # ----------------------------------------------------------------------------------------------------
    # RESET WHEN DATE CHANGES
    # ----------------------------------------------------------------------------------------------------
    @api.onchange('current_shiftatt_date')
    def _onchange_current_shiftatt_date(self):
        self.status = False
        self.out_status = False
        self.late_time = False
        self.out_late_time = False
        self.check_in = False
        self.check_out = False
        self.worked_hours = 0

    # ----------------------------------------------------------------------------------------------------
    # HELPER FUNCTION - MINUTES TO HOURS FORMAT
    # ----------------------------------------------------------------------------------------------------
    def _minutes_to_hours_format(self, total_minutes):
        """Convert minutes to hours format (1h 30m or decimal)"""
        if not total_minutes:
            return "0h 00m"

        # OPTION 1: Hours and Minutes format (1h 30m)
        hours = total_minutes // 60
        minutes = total_minutes % 60

        # OPTION 2: Decimal format (1.5 hours)
        # decimal_hours = total_minutes / 60
        # return f"{decimal_hours:.2f}h"

        return f"{hours}h {minutes:02d}m"

    # ----------------------------------------------------------------------------------------------------
    # MAIN LOGIC — WITH HOURS FORMAT
    # ----------------------------------------------------------------------------------------------------
    @api.depends('check_in', 'check_out', 'employee_id.employee_shift')
    def _compute_shift_status(self):
        for rec in self:
            try:
                # Reset values
                result_status = False
                result_out_status = False
                result_late_time = False
                result_out_late_time = False

                employee = rec.employee_id
                shift = rec.new_shift

                if not employee or not shift:
                    rec.status = result_status
                    rec.out_status = result_out_status
                    rec.late_time = result_late_time
                    rec.out_late_time = result_out_late_time
                    continue

                _logger.info("======= PROCESSING ATTENDANCE ID %s =======", rec.id)
                _logger.info("Employee: %s | Shift: %s", employee.name, shift.name)

                # --------------------------------------------------------------
                # CHECK IN LOGIC
                # --------------------------------------------------------------
                if rec.check_in:
                    # Convert check_in to local time (Asia/Karachi)
                    ci_utc = rec.check_in
                    local_tz = pytz.timezone('Asia/Karachi')
                    ci_local = ci_utc.astimezone(local_tz)

                    # Get hour and minute from check-in time
                    ci_hour = ci_local.hour
                    ci_minute = ci_local.minute
                    ci_total_minutes = ci_hour * 60 + ci_minute

                    # Get shift start time in minutes
                    shift_start_hour = int(shift.shift_start)
                    shift_start_minute = int((shift.shift_start - shift_start_hour) * 60)
                    shift_start_total_minutes = shift_start_hour * 60 + shift_start_minute

                    # Calculate allowed time (with margin)
                    margin_minutes = int(shift.margin * 60)
                    allowed_start_minutes = shift_start_total_minutes + margin_minutes

                    _logger.info("Check-In (Local): %s:%s", ci_hour, ci_minute)
                    _logger.info("Shift Start: %s:%s | Allowed Start: %s minutes",
                                 shift_start_hour, shift_start_minute, allowed_start_minutes)

                    if ci_total_minutes <= allowed_start_minutes:
                        result_status = "PresentOnTime"
                        result_late_time = "0h 00m"
                        _logger.info("Check-In Result: Present On Time")
                    else:
                        late_minutes = ci_total_minutes - shift_start_total_minutes
                        result_status = "LateArrival"
                        # Convert minutes to hours format
                        result_late_time = self._minutes_to_hours_format(late_minutes)
                        _logger.info("Check-In Result: Late Arrival (%s minutes = %s)",
                                     late_minutes, result_late_time)

                # --------------------------------------------------------------
                # CHECK OUT LOGIC
                # --------------------------------------------------------------
                if rec.check_out:
                    # Convert check_out to local time (Asia/Karachi)
                    co_utc = rec.check_out
                    local_tz = pytz.timezone('Asia/Karachi')
                    co_local = co_utc.astimezone(local_tz)

                    # Get hour and minute from check-out time
                    co_hour = co_local.hour
                    co_minute = co_local.minute
                    co_total_minutes = co_hour * 60 + co_minute

                    # Calculate shift end time
                    shift_end_hour = shift.shift_start + shift.shift_duration
                    if shift_end_hour >= 24:
                        shift_end_hour -= 24

                    shift_end_hour_int = int(shift_end_hour)
                    shift_end_minute = int((shift_end_hour - shift_end_hour_int) * 60)
                    shift_end_total_minutes = shift_end_hour_int * 60 + shift_end_minute

                    # Calculate allowed end time (with margin)
                    margin_minutes = int(shift.margin * 60)
                    allowed_end_minutes = shift_end_total_minutes - margin_minutes

                    _logger.info("Check-Out (Local): %s:%s", co_hour, co_minute)
                    _logger.info("Shift End: %s:%s | Allowed End: %s minutes",
                                 shift_end_hour_int, shift_end_minute, allowed_end_minutes)

                    if co_total_minutes >= allowed_end_minutes:
                        result_out_status = "PresentOnTime"
                        result_out_late_time = "0h 00m"
                        _logger.info("Check-Out Result: Present On Time")
                    else:
                        early_minutes = shift_end_total_minutes - co_total_minutes
                        result_out_status = "EarlyDeparture"
                        # Convert minutes to hours format
                        result_out_late_time = self._minutes_to_hours_format(early_minutes)
                        _logger.info("Check-Out Result: Early Departure (%s minutes = %s)",
                                     early_minutes, result_out_late_time)

                # Assign results to the record
                rec.status = result_status
                rec.out_status = result_out_status
                rec.late_time = result_late_time
                rec.out_late_time = result_out_late_time

            except Exception as e:
                _logger.error(
                    "ERROR in _compute_shift_status for Attendance ID %s: %s",
                    rec.id, e, exc_info=True
                )
                # Default values in case of error
                rec.status = False
                rec.out_status = False
                rec.late_time = False
                rec.out_late_time = False

    # ----------------------------------------------------------------------------------------------------
    # OVERRIDES
    # ----------------------------------------------------------------------------------------------------
    # @api.model
    # def create(self, vals):
    #     rec = super().create(vals)
    #     return rec

    # def write(self, vals):
    #     result = super().write(vals)
    #     return result
