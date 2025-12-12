from odoo import api, fields, models, _
from datetime import date, datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class ItemWiseSaleReportTemplate(models.AbstractModel):
    _name = 'report.sale_reports_baykee.item_wise_sale_temp'
    _description = 'Item Wise Sale Report Template'

    @api.model
    def _get_report_values(self, docids, data=None):

        data_temp = []
        docs = self.env['item.wise.sale.report'].browse(docids[0])
        company_id = self.env.user.company_id
        start_date = docs.start_date
        end_date = docs.end_date
        sale_person = docs.sale_person.ids if docs.sale_person else []
        analytic_account = docs.analytic_account_id.ids if docs.analytic_account_id else []
        analytic_distribution = docs.analytic_distribution or {}  # 🔑 JSON replace for analytic_tag_id
        product_id = docs.product_id

        prod_domain = []
        product_list = []
        for p in product_id:
            product_list.append(p.id)
        if product_list:
            prod_domain += [('id', 'in', product_list)]

        products_search = self.env['product.product'].search(prod_domain)

        for product in products_search:
            temp = []
            domain = [
                ('order_id.date_order', '>=', start_date),
                ('order_id.date_order', '<=', end_date),
                ('product_id', '=', product.id)
            ]
            if sale_person:
                domain.append(('salesman_id', 'in', sale_person))
            if analytic_account:
                domain.append(('analytic_account_id', 'in', analytic_account))

            # 🔑 handle analytic_distribution
            if analytic_distribution:
                for acc_id, percentage in analytic_distribution.items():
                    domain.append(('analytic_distribution', 'like', acc_id))

            sale_order_line = self.env['sale.order.line'].search(domain).sorted(key=lambda r: r.salesman_id)

            for line in sale_order_line:
                invoice = self.env['account.move'].search([
                    ('invoice_origin', '=', line.order_id.name),
                    ('ref', 'not ilike', 'Reversal of'),
                    ('state', '=', 'posted')
                ])
                vals = {
                    'so': line.order_id.name,
                    'sale_person': line.salesman_id.name,
                    'quantity': line.product_uom_qty,
                    'unit_price': line.price_unit,
                    'total_price': line.price_subtotal,
                    'order_date': invoice.invoice_date,
                }
                if invoice:
                    temp.append(vals)

            product_variant = [var.name for var in product.product_template_variant_value_ids]
            result = ', '.join(product_variant)

            data_temp.append([
                product.name + ' ' + result,
                temp,
                start_date,
                end_date
            ])

        return {
            'doc_ids': self.ids,
            'doc_model': 'item.wise.sale.report',
            'dat': data_temp,
            'docs': docs,
            'company_id': company_id,
            'analytic_accounts': docs.analytic_account_id,
            'analytic_distribution': docs.analytic_distribution,  # ✅ pass to template
            'data': data,
        }
