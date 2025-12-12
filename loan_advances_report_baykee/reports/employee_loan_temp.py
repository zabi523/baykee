from odoo import models, fields, api
from datetime import datetime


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

            if month:
                domain.append(('payment_date', '>=', f"{year}-{month.zfill(2)}-01"))
                domain.append(('payment_date', '<=', f"{year}-{month.zfill(2)}-31"))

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
