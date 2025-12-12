from odoo import models, fields, api, _


class AccountMove(models.Model):
    _inherit = 'account.move'

    # ✅ Define the missing field
    expected_currency_rate = fields.Float(
        string="Expected Currency Rate",
        help="Shows the expected exchange rate used for this transaction.",
        digits=(12, 6),  # optional, you can adjust precision
    )

    @api.model
    def create(self, vals):
        move = super(AccountMove, self).create(vals)
        move.add_data()
        return move

    def write(self, vals):
        res = super(AccountMove, self).write(vals)
        self.add_data()
        return res

    def add_data(self):
        for move in self:
            if move.move_type in ['out_invoice', 'in_invoice', 'in_refund', 'out_refund', 'in_receipt', 'out_receipt']:
                for line in move.line_ids:
                    label = move.invoice_origin
                    if not line.name:
                        line.write({'name': label})
