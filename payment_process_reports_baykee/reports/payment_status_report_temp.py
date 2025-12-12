from odoo import api, fields, models, _
from datetime import date, datetime, timedelta


class PaymentStatusReport(models.AbstractModel):
    _name = 'report.payment_process_reports_baykee.payment_status_report'
    _description = 'Payment Status Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        wizard = self.env['payment.status.wiz'].browse(docids)

        domain = []
        if wizard.state:
            domain.append(('state', '=', wizard.state))
        if wizard.division_id:
            domain.append(('division_id', 'in', wizard.division_id.ids))
        if wizard.analytic_account_id:
            domain.append(('analytic_account_id', 'in', wizard.analytic_account_id.ids))
        if wizard.payment_mode:
            domain.append(('payment_mode', 'in', wizard.payment_mode.ids))

        # Comment out date filtering for now
        # if wizard.start_date:
        #     domain.append(('date', '>=', wizard.start_date))
        # if wizard.end_date:
        #     domain.append(('date', '<=', wizard.end_date))

        payment_process_records = self.env['payment.process'].search(domain)

        data_temp = []
        temp = []
        for payment in payment_process_records:
            vals = {
                'ref': payment.name,
                'term': payment.term,
                'desc': payment.purpose,
                'status': payment.payment_status,
                'amount': payment.amount,
            }
            temp.append(vals)

        data_temp.append(temp)
        company_id = self.env.user.company_id

        return {
            'doc_ids': docids,
            'doc_model': 'payment.status.wiz',
            'dat': data_temp,
            'docs': wizard,
            'company_id': company_id,
            'data': data,
        }