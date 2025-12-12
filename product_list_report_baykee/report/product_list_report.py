from odoo import models, api

class ProductListReport(models.AbstractModel):
    _name = "report.product_list_report_baykee.product_list_template"
    _description = "Product List Hierarchy Report"

    def _get_category_tree(self, categories):
        result = []

        for c in categories:
            # Products under this category
            products = self.env['product.template'].search([
                ('categ_id', '=', c.id)
            ])

            # Subcategories
            subcategories = self._get_category_tree(c.child_id)

            # Tree structure used by QWeb template
            result.append({
                'category': c,
                'products': products,
                'subcategories': subcategories,
            })

        return result

    @api.model
    def _get_report_values(self, docids, data=None):
        # Only top-level categories (no parent)
        top_categories = self.env['product.category'].search([('parent_id', '=', False)])

        return {
            'categories': self._get_category_tree(top_categories),
        }
