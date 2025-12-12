from odoo import tools
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
import pytz
from zk import ZK, const


class ZkMachineAttendance(models.Model):
    _name = 'zk.machine.attendance'
    _inherit = 'hr.attendance'

    device_id = fields.Char(string='Biometric Device ID')
    punching_day = fields.Date(string='Date')
    attendance_type = fields.Selection([('1', 'Finger'),
                                        ('15', 'Face'),
                                        ('2', 'Card'),
                                        ('3', 'Password'),
                                        ('0', 'Password'),
                                        ('4', 'Card')], string='Category')
    punching_time = fields.Datetime(string='Punching Time')
    address_id = fields.Many2one('res.partner', string='Working Address')
    location_device = fields.Char(string='Location')

    # # NAYE FIELDS ADD KARO
    is_check_in = fields.Boolean(string='Is Check-In')
    is_check_out = fields.Boolean(string='Is Check-Out')


class ReportZkDevice(models.Model):
    _name = 'zk.report.daily.attendance'
    _auto = False
    _order = 'punching_day desc'

    # Fields
    name = fields.Many2one('hr.employee', string='Employee')
    punching_day = fields.Date(string='Date')
    address_id = fields.Many2one('res.partner', string='Working Address')
    attendance_type = fields.Selection(
        [('1', 'Finger'), ('15', 'Face'), ('2', 'Card'), ('3', 'Password'), ('0', 'Password'), ('4', 'Card')],
        string='Category')
    punching_time = fields.Datetime(string='Punching Time')
    location_device = fields.Char(string='Location')

    def init(self):
        tools.drop_view_if_exists(self._cr, 'zk_report_daily_attendance')
        self._cr.execute("""
            create or replace view zk_report_daily_attendance as (
                select
                    min(z.id) as id,
                    z.employee_id as name,
                    z.punching_day as punching_day,
                    z.address_id as address_id,
                    z.attendance_type as attendance_type,
                    z.punching_time as punching_time,
                    z.location_device as location_device
                from zk_machine_attendance z
                join hr_employee e on (z.employee_id = e.id)
                group by
                    z.employee_id,
                    z.punching_day,
                    z.address_id,
                    z.attendance_type,
                    z.punching_time,
                    z.location_device
            )
        """)

    #
    def unlink(self):
        # """ Delete from original table """
        for record in self:
            def action_create_log(self):
                if not self.employee_id:
                    raise ValidationError("Please select an employee.")

        vals = {
            'employee_id': self.employee_id.id,
            'punching_day': self.punching_time.date(),
            'punching_time': self.punching_time,
            'attendance_type': self.attendance_type,
            'address_id': self.address_id.id if self.address_id else False,
            'location_device': self.location_device or '',
            'is_check_in': self.is_check_in,
            'is_check_out': self.is_check_out,
        }

        # Insert directly into the table
        self.env['zk.machine.attendance'].create(vals)

        return {
            'type': 'ir.actions.client',
            'tag': 'reload',  # refresh the view
        }
        self.env['zk.machine.attendance'].search([
            ('employee_id', '=', record.name.id),
            ('punching_day', '=', record.punching_day),
            ('punching_time', '=', record.punching_time)
        ]).unlink()
        return True


class ZkAttendanceWizard(models.TransientModel):
    _name = 'zk.attendance.wizard'
    _description = "Wizard to create custom attendance log"

    employee_id = fields.Many2one('hr.employee', string="Employee", required=True)
    punching_time = fields.Datetime(string="Punching Time", required=True, default=fields.Datetime.now)
    attendance_type = fields.Selection([
        ('1', 'Finger'),
        ('15', 'Face'),
        ('2', 'Card'),
        ('3', 'Password'),
        ('0', 'Password'),
        ('4', 'Card')
    ], string="Attendance Type", required=True, default='1')
    address_id = fields.Many2one('res.partner', string="Working Address")
    location_device = fields.Char(string="Location")
    is_check_in = fields.Boolean(string='Check-In Time')
    is_check_out = fields.Boolean(string='Check-Out Time')

    def action_create_log(self):
        """Create attendance log in zk.machine.attendance table"""
        if not self.employee_id:
            raise ValidationError("Please select an employee.")

        vals = {
            'employee_id': self.employee_id.id,
            'punching_day': self.punching_time.date(),
            'punching_time': self.punching_time,
            'attendance_type': self.attendance_type,
            'address_id': self.address_id.id if self.address_id else False,
            'location_device': self.location_device or '',
            'is_check_in': self.is_check_in,
            'is_check_out': self.is_check_out,
        }

        # Insert directly into the table
        self.env['zk.machine.attendance'].create(vals)

        return {
            'type': 'ir.actions.client',
            'tag': 'reload',  # refresh the view
        }
