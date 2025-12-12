from odoo import models, fields


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    analytic_account_id = fields.Many2one(
        'account.analytic.account',
        string="Analytic Account"
    )
    header_analytic_distribution = fields.Many2one(
        'account.analytic.account', 
        string='Analytic Distribution'
    )    
   
    analytic_precision = fields.Float(
        string='Analytic Precision'
    )
