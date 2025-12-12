import json
import requests
from datetime import datetime, timedelta
import logging
from odoo import api, fields, models
from odoo.exceptions import UserError
from zk import ZK

log = logging.getLogger(__name__)


class ZkMachine(models.Model):
    _name = 'zk.machine'
    _description = 'ZK Attendance Machine'

    name = fields.Char(string='Machine', required=True)
    machine_ip = fields.Char("Machine IP/DNS", required=True)
    port_no = fields.Integer(string='Port No', required=True, default=4370)
    address_id = fields.Many2one('res.partner', string='Working Address')
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.user.company_id.id)
    zk_timeout = fields.Integer(string='ZK Timeout', required=True, default=120)
    zk_after_date = fields.Datetime(string='Attend Start Date')
    machine_location = fields.Char(string="Machine Location")
    last_run_status = fields.Boolean('Machine OK', default=False)
    last_error_msg = fields.Char("Last Error")
    serial_num = fields.Char("Serial num", readonly=True)

    def try_connection(self):
        conn, _ = self.connect()
        res = {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Connection status',
                'message': '',
                'sticky': False,
            }
        }
        if conn:
            try:
                machine_time = conn.get_time()
                res['params']['message'] = f'SUCCESS - Machine Time: {machine_time}'
            except:
                res['params']['message'] = 'SUCCESS - (Cannot read machine time)'
            conn.disconnect()
            res['params']['type'] = 'success'
        else:
            res['params']['message'] = f"Failed to connect: {self.last_error_msg}"
            res['params']['type'] = 'danger'

        return res

    def connect(self):
        zk, conn = None, None
        try:
            zk = ZK(self.machine_ip, port=self.port_no, password=0, timeout=self.zk_timeout, ommit_ping=True)
            conn = zk.connect()
            self.last_run_status = True
            self.last_error_msg = None
            self.serial_num = conn.get_serialnumber()
        except Exception as ex:
            log.error("Failed to connect to: %s[%s:%s]", self.name, self.machine_ip, self.port_no, exc_info=1)
            self.last_run_status, self.last_error_msg = False, str(ex)
        return conn, zk

    def clear_attendance(self):
        conn = None
        try:
            conn, _ = self.connect()
            if conn:
                conn.clear_attendance()
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': 'Success',
                        'message': 'Attendance data cleared from machine successfully!',
                        'type': 'success',
                        'sticky': False,
                    }
                }
            else:
                raise UserError("Machine connection failed!")

        except Exception as e:
            log.error(f"Error clearing attendance: {e}")
            raise UserError(f"Failed to clear attendance: {e}")
        finally:
            if conn:
                conn.disconnect()

    def cron_download(self):
        machines = self.env['zk.machine'].search([])
        for machine in machines:
            machine.download_attendance()

    def download_attendance(self):
        log.info("++++++++++++ ZK Attendance Sync Started ++++++++++++++++")
        zk_attendance = self.env['zk.machine.attendance']
        hr_attendance = self.env['hr.attendance']
        conn = None

        total_logs = 0
        imported_logs = 0
        ignored_logs = 0
        check_in_out_created = 0

        try:
            conn, _ = self.connect()
            if not conn:
                raise UserError("Machine connection failed!")

            attendance = conn.get_attendance()
            total_logs = len(attendance)
            log.info(f"Total logs found: {total_logs}")

            attendance_dict = {}

            for att in attendance:
                try:
                    # ⛔ ORIGINAL TIME → ✔ SUBTRACT 5 HOURS
                    machine_timestamp = att.timestamp - timedelta(hours=5)
                    punching_time = machine_timestamp.strftime("%Y-%m-%d %H:%M:%S")
                    punching_date = punching_time.split()[0]

                    employee = self.env['hr.employee'].search([
                        ('machine_id', '=', att.user_id)
                    ], limit=1)

                    if not employee:
                        ignored_logs += 1
                        log.warning(f"No employee found for machine ID: {att.user_id}")
                        continue

                    # Save raw log
                    zk_attendance.create({
                        'employee_id': employee.id,
                        'device_id': att.user_id,
                        'punching_day': punching_date,
                        'attendance_type': str(att.status),
                        'location_device': self.machine_ip,
                        'punching_time': punching_time,
                    })

                    imported_logs += 1

                    key = (employee.id, punching_date)
                    attendance_dict.setdefault(key, []).append({
                        'time': punching_time,
                        'timestamp': machine_timestamp,
                        'employee_id': employee.id
                    })

                except Exception as e:
                    ignored_logs += 1
                    log.error(f"Error processing log: {e}")

            # Create check-in/out automatically
            for (emp_id, punch_date), punches in attendance_dict.items():
                try:
                    sorted_punches = sorted(punches, key=lambda x: x['timestamp'])

                    check_in = sorted_punches[0]['time']

                    if len(sorted_punches) > 1:
                        check_out = sorted_punches[-1]['time']
                    else:
                        check_out_dt = sorted_punches[0]['timestamp'] + timedelta(hours=8)
                        check_out = check_out_dt.strftime("%Y-%m-%d %H:%M:%S")

                    existing = hr_attendance.search([
                        ('employee_id', '=', emp_id),
                        ('check_in', '>=', f"{punch_date} 00:00:00"),
                        ('check_in', '<=', f"{punch_date} 23:59:59")
                    ], limit=1)

                    if not existing:
                        hr_attendance.create({
                            'employee_id': emp_id,
                            'check_in': check_in,
                            'check_out': check_out,
                        })
                        check_in_out_created += 1
                    elif not existing.check_out:
                        existing.write({'check_out': check_out})

                except Exception as e:
                    log.error(f"Error creating attendance for {emp_id}: {e}")

            self.env.cr.commit()
            log.info("++++++++++++ ZK Attendance Sync Completed +++++++++++++++")

        except Exception as e:
            log.error(f"Attendance download error: {e}")
            raise UserError(f"Attendance download failed: {e}")

        finally:
            if conn:
                try:
                    conn.disconnect()
                except:
                    pass

        message = (
            f"✅ ZK Sync Complete!\n"
            f"Total Logs: {total_logs}\n"
            f"Imported: {imported_logs}\n"
            f"Ignored: {ignored_logs}\n"
            f"Attendance Records: {check_in_out_created}"
        )

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Sync Report',
                'message': message,
                'sticky': False,
                'type': 'success',
            }
        }

    # ---------------------------------------------------------
    #   NEW FUNCTION — CREATE OVERVIEW (CHECK-IN/OUT) MANUALLY
    # ---------------------------------------------------------
    def create_overview_attendance(self):
        hr_attendance = self.env['hr.attendance']
        zk_attendance = self.env['zk.machine.attendance']

        records = zk_attendance.search([])

        overview_dict = {}

        for rec in records:
            key = (rec.employee_id.id, rec.punching_day)
            overview_dict.setdefault(key, []).append(rec)

        created = 0
        updated = 0

        for (emp_id, punch_date), punches in overview_dict.items():
            punches_sorted = sorted(punches, key=lambda x: x.punching_time)

            check_in = punches_sorted[0].punching_time
            check_out = punches_sorted[-1].punching_time

            existing = hr_attendance.search([
                ('employee_id', '=', emp_id),
                ('check_in', '>=', f"{punch_date} 00:00:00"),
                ('check_in', '<=', f"{punch_date} 23:59:59")
            ], limit=1)

            if not existing:
                hr_attendance.create({
                    'employee_id': emp_id,
                    'check_in': check_in,
                    'check_out': check_out,
                })
                created += 1
            else:
                existing.write({'check_out': check_out})
                updated += 1

        msg = f"Overview Created: {created}, Updated: {updated}"

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Overview Attendance',
                'message': msg,
                'type': 'success',
                'sticky': False,
            }
        }





class BaykeeUser(models.Model):
    _name = 'baykee.user'
    _description = 'Baykee User'
    _rec_name = 'user_id'

    name = fields.Char(string="name")
    user_id = fields.Char()
