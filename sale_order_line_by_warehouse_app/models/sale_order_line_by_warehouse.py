# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.tools.float_utils import float_round, float_compare
from odoo.tools.misc import get_lang


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    @api.onchange('warehouse_id')
    def onchange_warehouses_id(self):
        """Default order line warehouse to order's warehouse"""
        for order in self:
            if order.warehouse_id:
                for line in order.order_line:
                    line.warehouses_id = order.warehouse_id.id


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    warehouses_id = fields.Many2one('stock.warehouse', string="Warehouse")
    is_warehouse = fields.Boolean(
        compute="_compute_is_warehouse",
        store=False
    )

    @api.depends_context("company")
    def _compute_is_warehouse(self):
        """Show/hide warehouse field based on company setting"""
        for line in self:
            line.is_warehouse = line.env.company.allow_warehouse

    @api.onchange('product_id', 'order_id', 'order_id.warehouse_id')
    def set_required_warehouse(self):
        """Set default warehouse on line based on order"""
        if self.order_id.warehouse_id:
            self.warehouses_id = self.order_id.warehouse_id.id

    def _action_launch_stock_rule(self, previous_product_uom_qty=False):
        """Custom procurement rule with line warehouse"""
        if not self.env.company.allow_warehouse:
            return super()._action_launch_stock_rule(previous_product_uom_qty)

        precision = self.env['decimal.precision'].precision_get('Product Unit of Measure')
        procurements = []

        for line in self:
            if line.state != 'sale' or line.product_id.type not in ('consu', 'product'):
                continue

            qty = line._get_qty_procurement(previous_product_uom_qty)
            if float_compare(qty, line.product_uom_qty, precision_digits=precision) >= 0:
                continue

            group_id = line._get_procurement_group()
            if not group_id:
                group_id = self.env['procurement.group'].create(line._prepare_procurement_group_vals())
                line.order_id.procurement_group_id = group_id
            else:
                updates = {}
                if group_id.partner_id != line.order_id.partner_shipping_id:
                    updates['partner_id'] = line.order_id.partner_shipping_id.id
                if group_id.move_type != line.order_id.picking_policy:
                    updates['move_type'] = line.order_id.picking_policy
                if updates:
                    group_id.write(updates)

            values = line._prepare_procurement_values(group_id=group_id)

            if line.warehouses_id:
                values.update({'warehouse_id': line.warehouses_id.id})

            product_qty = line.product_uom_qty - qty
            line_uom = line.product_uom
            quant_uom = line.product_id.uom_id
            product_qty, procurement_uom = line_uom._adjust_uom_quantities(product_qty, quant_uom)

            procurements.append(self.env['procurement.group'].Procurement(
                line.product_id, product_qty, procurement_uom,
                line.order_id.partner_shipping_id.property_stock_customer,
                line.name, line.order_id.name, line.order_id.company_id, values,
            ))

        if procurements:
            self.env['procurement.group'].run(procurements)

        return True

    @api.onchange('product_id', 'warehouses_id', 'product_uom_qty')
    def product_id_change(self):
        """Set price/taxes and show warning if not enough stock in warehouse"""
        if not self.product_id:
            return

        # product attributes cleanup
        valid_values = self.product_id.product_tmpl_id.valid_product_template_attribute_line_ids.product_template_value_ids
        self.product_custom_attribute_value_ids = self.product_custom_attribute_value_ids.filtered(
            lambda pacv: pacv.custom_product_template_attribute_value_id in valid_values
        )
        self.product_no_variant_attribute_value_ids = self.product_no_variant_attribute_value_ids.filtered(
            lambda ptav: ptav._origin in valid_values
        )

        vals = {}
        if not self.product_uom or (self.product_id.uom_id != self.product_uom):
            vals['product_uom'] = self.product_id.uom_id
            vals['product_uom_qty'] = self.product_uom_qty or 1.0

        product = self.product_id.with_context(
            lang=get_lang(self.env, self.order_id.partner_id.lang).code,
            partner=self.order_id.partner_id,
            quantity=vals.get('product_uom_qty') or self.product_uom_qty,
            date=self.order_id.date_order,
            pricelist=self.order_id.pricelist_id.id,
            uom=self.product_uom.id,
        )

        vals.update(name=self.get_sale_order_line_multiline_description_sale(product))
        self._compute_tax_id()

        if self.order_id.pricelist_id and self.order_id.partner_id:
            vals['price_unit'] = self.env['account.tax']._fix_tax_included_price_company(
                self._get_display_price(product),
                product.taxes_id,
                self.tax_id,
                self.company_id,
            )
        self.update(vals)

        # check stock in selected warehouse
        result = {}
        if self.warehouses_id:
            res = self._compute_quantities_dict(
                self.product_id,
                warehouse_id=self.warehouses_id,
                from_date=self._context.get('from_date'),
                to_date=self._context.get('to_date'),
            )
            qty_available = res.get(self.product_id.id, {}).get('qty_available', 0.0)
            if qty_available <= 0.0 or self.product_uom_qty > qty_available:
                message = _(
                    'You plan to sell %s %s of %s but you only have %s %s available in %s warehouse.'
                ) % (
                              self.product_uom_qty, self.product_uom.name,
                              self.product_id.display_name,
                              qty_available, product.uom_id.name,
                              self.warehouses_id.name,
                          )
                result = {'warning': {'title': _('Not enough inventory!'), 'message': message}}

        return result
