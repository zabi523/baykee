# -*- coding: utf-8 -*-
from odoo import models, fields


class ProductTemplate(models.Model):
    _inherit = "product.template"

    min_sale_price = fields.Float(string="Minimum Sale Price")


class ProductProduct(models.Model):
    _inherit = "product.product"

    min_sale_price = fields.Float(related="product_tmpl_id.min_sale_price", store=True)
