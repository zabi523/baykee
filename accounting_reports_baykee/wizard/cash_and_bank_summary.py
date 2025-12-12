import time
import math
import datetime
from datetime import datetime
import calendar
import logging
import calendar
from odoo.exceptions import UserError
import pdb
from odoo import api, fields, models, _, tools
from dateutil.relativedelta import relativedelta
from datetime import timedelta
import logging

_logger = logging.getLogger(__name__)
import io

try:
    import xlwt
except ImportError:
    _logger.debug('Cannot `import xlwt`.')

try:
    import cStringIO
except ImportError:
    _logger.debug('Cannot `import cStringIO`.')

try:
    import base64
except ImportError:
    _logger.debug('Cannot `import base64`.')


class CashAndBankSummary(models.TransientModel):
    _name = 'cash.bank.summary.report'
    _description = "Cash and Bank Summary Report"

    start_date = fields.Date(string="Start Date", required=True, default=datetime.today().replace(day=1))

    @api.model
    def _default_end_date(self):
        first = datetime.today().replace(day=1)
        last = first + relativedelta(months=1) + timedelta(days=-1)
        return last

    end_date = fields.Date(string="End Date", required=True,
                           default=_default_end_date)
    fold = fields.Selection([
        ('0', 'Yes'),
        ('1', 'No')], string="Fold", required=True, default='0')

    posted = fields.Selection([
        ('0', 'Yes'),
        ('1', 'No')], string="Posted Entries", required=True, default='0')

    def export_cash_and_bank_summary(self):
        self.ensure_one()
        [data] = self.read()
        datas = {
            'ids': [],
            'model': 'cash.bank.summary.report',
            'form': data
        }
        return self.env.ref('accounting_reports_baykee.action_cash_bank_summary_report_template').with_context(
            landscape=False).report_action(self, data=datas, config=False)

    def export_excel(self):
        self.ensure_one()
        [data] = self.read()
        start_date = self.start_date
        end_date = self.end_date
        fold = self.fold
        post = self.posted
        main = []
    
        # ✅ Get Bank and Cash accounts directly using `internal_group`
        accounts = self.env['account.account'].search([
            ('internal_group', 'in', ['bank', 'cash'])
        ])
    
        for chart in accounts:
            # Get opening balance
            domain_opening = [('date', '<', start_date), ('account_id', '=', chart.id)]
            if post == '0':
                domain_opening.append(('move_id.state', '=', 'posted'))
    
            open_balance = self.env['account.move.line'].search(domain_opening)
            open_bal = sum(open_balance.mapped('balance'))

            if fold == '1':
                main.append({
                    'account': chart.code + ' ' + chart.name,
                    'open_bal': open_bal,
                    'narration': False,
                    'receipt': False,
                    'payment': False,
                    'close_bal': open_bal,
                })

                domain_lines = [('date', '>=', start_date), ('date', '<=', end_date), ('account_id', '=', chart.id)]
                if post == '0':
                    domain_lines.append(('move_id.state', '=', 'posted'))
    
                move_lines = self.env['account.move.line'].search(domain_lines, order='id')
                for line in move_lines:
                    open_bal += line.balance
                    main.append({
                        'account': False,
                        'open_bal': False,
                        'narration': line.name,
                        'receipt': line.debit,
                        'payment': line.credit,
                        'close_bal': open_bal,
                    })

            if fold == '0':
                debit = credit = 0
                domain_lines = [('date', '>=', start_date), ('date', '<=', end_date), ('account_id', '=', chart.id)]
                if post == '0':
                    domain_lines.append(('move_id.state', '=', 'posted'))
    
                move_lines = self.env['account.move.line'].search(domain_lines)
                debit = sum(move_lines.mapped('debit'))
                credit = sum(move_lines.mapped('credit'))
                close_bal = open_bal + debit - credit
    
                main.append({
                    'account': chart.code + ' ' + chart.name,
                    'open_bal': open_bal,
                    'narration': False,
                    'receipt': debit,
                    'payment': credit,
                    'close_bal': close_bal,
                })
    
        datas = {
            'ids': [],
            'model': 'cash.bank.summary.report',
            'form': data,
            'main': main,
        }

        return self.env.ref('accounting_reports_baykee.action_cash_bank_summary_report_xlsx').with_context(
            landscape=False
        ).report_action(self, data=datas, config=False)

