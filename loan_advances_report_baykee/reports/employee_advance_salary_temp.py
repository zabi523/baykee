from odoo import models, fields, api
from datetime import datetime
import calendar


class EmployeeAdvanceSalaryReport(models.AbstractModel):
    _name = 'report.loan_advances_report_baykee.advance_salary_report'
    _description = 'Advance Salary Report'

    @api.model
    def _get_report_values(self, docids=None, data=None):
        # Get filter parameters from data
        domain = [('type', '=', 'ad_sal')]  # Only advance salary records

        if data:
            month = data.get('month')
            year = data.get('year')
            department_id = data.get('department_id')

            # Use payment_date for filtering instead of month field
            if month and year:
                # Create proper date range for the selected month and year
                start_date = f"{year}-{month.zfill(2)}-01"

                # Calculate last day of the month dynamically
                last_day = calendar.monthrange(int(year), int(month))[1]
                end_date = f"{year}-{month.zfill(2)}-{last_day}"

                domain.append(('payment_date', '>=', start_date))
                domain.append(('payment_date', '<=', end_date))

            if department_id:
                domain.append(('department_id', '=', department_id))

        # Get the actual loan records based on the domain
        loans = self.env['hr.advance.loan'].search(domain)

        # Get company
        company = self.env.company

        # Prepare month name for display
        month_names = {
            '1': 'January', '2': 'February', '3': 'March', '4': 'April',
            '5': 'May', '6': 'June', '7': 'July', '8': 'August',
            '9': 'September', '10': 'October', '11': 'November', '12': 'December'
        }
        month_name = month_names.get(data.get('month', ''), 'All') if data else 'All'

        # Prepare department name for display
        department_name = 'All Departments'
        if data and data.get('department_id'):
            department = self.env['hr.department'].browse(data['department_id'])
            department_name = department.name if department.exists() else 'All Departments'

        # Prepare report values
        return {
            'doc_ids': loans.ids,
            'doc_model': 'hr.advance.loan',
            'docs': loans,
            'company_id': company,
            'month': month_name,
            'year': data.get('year', 'All') if data else 'All',
            'department': department_name,
            'data': data or {},
        }


class EmployeeLoanReport(models.AbstractModel):
    _name = 'report.loan_advances_report_baykee.loan_employee_report'
    _description = 'Loan Employee Report'

    @api.model
    def _get_report_values(self, docids=None, data=None):
        # Get filter parameters from data
        domain = [('type', '=', 'loan')]  # Only loan records

        if data:
            month = data.get('month')
            year = data.get('year')
            department_id = data.get('department_id')

            # Use payment_date for filtering instead of month field
            if month and year:
                # Create proper date range for the selected month and year
                start_date = f"{year}-{month.zfill(2)}-01"

                # Calculate last day of the month dynamically
                last_day = calendar.monthrange(int(year), int(month))[1]
                end_date = f"{year}-{month.zfill(2)}-{last_day}"

                domain.append(('payment_date', '>=', start_date))
                domain.append(('payment_date', '<=', end_date))

            if department_id:
                domain.append(('department_id', '=', department_id))

        # Get the actual loan records based on the domain
        loans = self.env['hr.advance.loan'].search(domain)

        # Get company
        company = self.env.company

        # Prepare month name for display
        month_names = {
            '1': 'January', '2': 'February', '3': 'March', '4': 'April',
            '5': 'May', '6': 'June', '7': 'July', '8': 'August',
            '9': 'September', '10': 'October', '11': 'November', '12': 'December'
        }
        month_name = month_names.get(data.get('month', ''), 'All') if data else 'All'

        # Prepare department name for display
        department_name = 'All Departments'
        if data and data.get('department_id'):
            department = self.env['hr.department'].browse(data['department_id'])
            department_name = department.name if department.exists() else 'All Departments'

        # Prepare report values
        return {
            'doc_ids': loans.ids,
            'doc_model': 'hr.advance.loan',
            'docs': loans,
            'company_id': company,
            'month': month_name,
            'year': data.get('year', 'All') if data else 'All',
            'department': department_name,
            'data': data or {},
        }
