from odoo import models, fields, api, _

class HrContract(models.Model):
    _inherit = 'hr.contract'

    # Only add the amount fields if the selection fields already exist
    Deduction_EOBI_amount = fields.Monetary(string="EOBI Amount", default=0.0, tracking=True)
    Deduction_PF_amount = fields.Monetary(string="PF Amount", default=0.0, tracking=True)