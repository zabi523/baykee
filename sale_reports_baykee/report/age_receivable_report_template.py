from odoo import models, fields, api


class AgeReceivableTemplate(models.AbstractModel):
    _name = 'report.sale_reports_baykee.age_receivable_temp'
    _description = 'Age Receivable Template'

    @api.model
    def _get_report_values(self, docids, data=None):
        active_id = self.env.context.get('active_id')
        docs = self.env['age.receivable.report'].browse(active_id)

        #     if not docs:
        #         return {}
        #
        report_date = docs.date
        partners = docs.partner_id.ids or []
        analytic_accounts = docs.analytic_account_id.ids or []
        analytic_distribution = docs.analytic_distribution or {}
        #
        data_temp = []
        #
        #     # Partner filter
        part_domain = []
        if partners:
            part_domain.append(('id', 'in', partners))
        # #
        #     partner_search = self.env['res.partner'].search(part_domain)
        # #
        # #     for partner in partner_search:
        # #         temp_lines = []
        # #
        # #         # account.move.line filter
        # #         aml_domain = [
        # #             ('date', '<=', report_date),
        # #             ('partner_id', '=', partner.id),
        # #             ('move_id.state', '=', 'posted'),
        # #             ('move_id.move_type', '=', 'entry'),
        # #             ('account_id', '=', partner.property_account_receivable_id.id)
        # #         ]
        # #         if analytic_accounts:
        # #             aml_domain.append(('analytic_account_id', 'in', analytic_accounts))
        # #         if analytic_tags:
        # #             aml_domain.append(('analytic_tag_ids', 'in', analytic_tags))
        # #
        # #         move_lines = self.env['account.move.line'].search(aml_domain)
        # #
        # #         for move in move_lines:
        # #             temp_lines.append(
        # #                 self._prepare_line(move.move_name, move.date, partner, move.amount_currency, report_date)
        # #             )
        # #
        # #         # account.payment filter
        # #         pay_domain = [
        # #             ('date', '<=', report_date),
        # #             ('partner_id', '=', partner.id),
        # #             ('state', '=', 'posted'),
        # #             ('payment_type', '=', 'inbound'),
        # #             ('is_reconciled', '=', False),
        # #         ]
        # #         payments = self.env['account.payment'].search(pay_domain)
        # #
        # #         for payment in payments:
        # #             line_vals = self._prepare_line(payment.name, payment.date, partner, payment.amount, report_date)
        # #             # Payment ko negative lo
        # #             for k in ['as_data', '1-30', '31-60', '61-90', '91-120', 'older']:
        # #                 line_vals[k] = -line_vals[k]
        # #             temp_lines.append(line_vals)
        # #
        # #         # account.move (invoices) filter
        # #         inv_domain = [
        # #             ('invoice_date', '<=', report_date),
        # #             ('partner_id', '=', partner.id),
        # #             ('payment_state', 'in', ['not_paid', 'partial']),
        # #             ('state', '=', 'posted'),
        # #             ('move_type', 'in', ['out_invoice', 'out_refund', 'out_receipt']),
        # #         ]
        # #         if analytic_accounts:
        # #             inv_domain.append(('invoice_line_ids.analytic_account_id', 'in', analytic_accounts))
        # #         if analytic_tags:
        # #             inv_domain.append(('invoice_line_ids.analytic_tag_ids', 'in', analytic_tags))
        # #
        # #         invoices = self.env['account.move'].search(inv_domain)
        # #
        # #         for inv in invoices:
        # #             temp_lines.append(
        # #                 self._prepare_line(inv.name, inv.invoice_date_due, partner, inv.amount_total, report_date)
        # #             )
        # #
        # #         data_temp.append([partner.name, temp_lines])

        return {
            'doc_ids': docids,
            'doc_model': 'age.receivable.report',
            'docs': docs,
            'dat': data_temp,
            'analytic_accounts': docs.analytic_account_id,
            'analytic_distribution': docs.analytic_distribution or {},  # ✅

        }
