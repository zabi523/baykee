from odoo import api, models


class ProductCategoryReport(models.AbstractModel):
    _name = 'report.product_category_report_baykee.categ_list'
    _description = 'Product Category List Report (hierarchy)'

    def _build_tree(self, categories):
        """ Build a mapping of parent -> children """
        by_parent = {}
        for category in categories:
            parent_id = category.parent_id.id if category.parent_id else False
            by_parent.setdefault(parent_id, []).append(category)
        # Sort children by sequence then name
        for parent_id in by_parent:
            by_parent[parent_id].sort(key=lambda r: (getattr(r, 'sequence', 0) or 0, r.name or ''))
        return by_parent

    def _walk(self, by_parent, parent_id=False, level=0, counters=None):
        """ Depth-first traversal to generate hierarchy with account data """
        if counters is None:
            counters = []

        result = []
        children = by_parent.get(parent_id, [])
        for child in children:
            if len(counters) <= level:
                counters.append(0)
            counters[level] += 1
            counters = counters[:level + 1]

            number = ".".join(str(n) for n in counters)

            # Only include accounts at level 3
            if level == 2:
                cost_method = child.property_cost_method or "N/A"
                price_diff = (
                    child.property_account_creditor_price_difference_categ.display_name
                    if child.property_account_creditor_price_difference_categ else "N/A"
                )
                income_account = (
                    child.property_account_income_categ_id.display_name
                    if child.property_account_income_categ_id else "N/A"
                )
                expense_account = (
                    child.property_account_expense_categ_id.display_name
                    if child.property_account_expense_categ_id else "N/A"
                )
                downpayment_account = (
                    child.property_account_downpayment_categ_id.display_name
                    if child.property_account_downpayment_categ_id else "N/A"
                )
                stock_valuation_account = (
                    child.property_stock_valuation_account_id.display_name
                    if child.property_stock_valuation_account_id else "N/A"
                )
                stock_journal = (
                    child.property_stock_journal.display_name
                    if child.property_stock_journal else "N/A"
                )
                stock_input_account = (
                    child.property_stock_account_input_categ_id.display_name
                    if child.property_stock_account_input_categ_id else "N/A"
                )
                stock_output_account = (
                    child.property_stock_account_output_categ_id.display_name
                    if child.property_stock_account_output_categ_id else "N/A"
                )
                production_account = (
                    child.property_stock_account_production_cost_id.display_name
                    if child.property_stock_account_production_cost_id else "N/A"
                )
            else:
                cost_method = price_diff = income_account = expense_account = downpayment_account = ""
                stock_valuation_account = stock_journal = stock_input_account = stock_output_account = production_account = ""

            result.append({
                'id': child.id,
                'name': child.name,
                'level': level,
                'number': number,
                'cost_method': cost_method,
                'price_diff': price_diff,
                'income_account': income_account,
                'expense_account': expense_account,
                'downpayment_account': downpayment_account,
                'stock_valuation_account': stock_valuation_account,
                'stock_journal': stock_journal,
                'stock_input_account': stock_input_account,
                'stock_output_account': stock_output_account,
                'production_account': production_account,
            })

            # Recursively process children
            result += self._walk(by_parent, child.id, level + 1, list(counters))

        return result

    @api.model
    def _get_report_values(self, docids, data=None):
        categories = self.env['product.category'].search([])
        by_parent = self._build_tree(categories)
        ordered_categories = self._walk(by_parent)

        return {
            'doc_ids': docids,
            'doc_model': 'product.category',
            'data': data or {},
            'categories': ordered_categories,
        }
