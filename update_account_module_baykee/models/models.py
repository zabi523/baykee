import datetime
from odoo import api, fields, models, Command, _
from odoo.exceptions import RedirectWarning, UserError, ValidationError, AccessError
from collections import defaultdict


class UpdateAccountModuleBaykee(models.Model):
    _inherit = 'account.move'

    # Fields
    checked_uid = fields.Many2one('res.users', 'Checked By', tracking=True)
    checked_date = fields.Datetime('Checked Date', tracking=True)
    coo_uid = fields.Many2one('res.users', 'COO By', tracking=True)
    coo_date = fields.Datetime('COO Approved Date', tracking=True)
    ceo_uid = fields.Many2one('res.users', 'CEO By', tracking=True)
    ceo_date = fields.Datetime('CEO Approved Date', tracking=True)
    post_uid = fields.Many2one('res.users', 'Post By', tracking=True)
    post_date = fields.Datetime('POST Date', tracking=True)
    
    state = fields.Selection(selection=[
        ('draft', 'Draft'),
        ('check', 'To Check'),
        ('coo approval', 'COO Approval'), 
        ('ceo approval', 'CEO Approval'),
        ('approved', 'Approved'),
        ('posted', 'Posted'),
        ('rejected', 'Rejected'),
        ('cancel', 'Cancelled'),
    ], string='Status', required=True, readonly=True, copy=False, tracking=True,
        default='draft')

    @api.model
    def _get_default_journal(self):
        ''' Get the default journal.'''
        move_type = self._context.get('default_move_type', 'entry')
        if move_type in self.get_sale_types(include_receipts=True):
            journal_types = ['sale']
        elif move_type in self.get_purchase_types(include_receipts=True):
            journal_types = ['purchase']
        else:
            journal_types = self._context.get('default_move_journal_types', ['general'])

        if self._context.get('default_journal_id'):
            journal = self.env['account.journal'].browse(self._context['default_journal_id'])
            if move_type != 'entry' and journal.type not in journal_types:
                raise UserError(_(
                    "Cannot create an invoice of type %(move_type)s with a journal having %(journal_type)s as type.",
                    move_type=move_type,
                    journal_type=journal.type,
                ))
        else:
            journal = self._search_default_journal(journal_types)
        return journal

    @api.model
    def _search_default_journal(self):
        """Search for default journal based on journal types"""

    def _compute_name(self):
        """Override _compute_name method with proper NewId handling"""
        # Only process records that are not NewId and have proper IDs
        valid_records = self.filtered(lambda r: r.id and isinstance(r.id, int))
        
        if not valid_records:
            return
        
        def journal_key(move):
            return (move.journal_id, move.journal_id.refund_sequence and move.move_type)

        def date_key(move):
            return (move.date.year, move.date.month)
        
        grouped = defaultdict(  
            lambda: defaultdict(  
                lambda: {
                    'records': self.env['account.move'],
                    'format': False,
                    'format_values': False,
                    'reset': False
                }
            )
        )
        
        valid_records = valid_records.sorted(lambda m: (m.date, m.ref or '', m.id))
        highest_name = valid_records[0]._get_last_sequence() if valid_records else False

        # Group the moves by journal and month
        for move in valid_records:
            # Skip if move is not properly created yet
            if not move.id or isinstance(move.id, models.NewId):
                continue
                
            if not highest_name and move == valid_records[0] and not move.state == 'check' and move.date:
                pass
            elif (move.name and move.name != '/') or move.state not in ('check','posted'):
                try:
                    if not move.state in ('check','posted'):
                        move._constrains_date_sequence()
                    continue
                except ValidationError:
                    pass
                    
            group = grouped[journal_key(move)][date_key(move)]
            if not group['records']:
                move._set_next_sequence()
                group['format'], group['format_values'] = move._get_sequence_format_param(move.name)
                group['reset'] = move._deduce_sequence_number_reset(move.name)
            group['records'] += move

        # Fusion the groups depending on the sequence reset and the format used
        final_batches = []
        for journal_group in grouped.values():
            journal_group_changed = True
            for date_group in journal_group.values():
                if (
                    journal_group_changed
                    or final_batches[-1]['format'] != date_group['format']
                    or dict(final_batches[-1]['format_values'], seq=0) != dict(date_group['format_values'], seq=0)
                ):
                    final_batches += [date_group]
                    journal_group_changed = False
                elif date_group['reset'] == 'never':
                    final_batches[-1]['records'] += date_group['records']
                elif (
                    date_group['reset'] == 'year'
                    and final_batches[-1]['records'][0].date.year == date_group['records'][0].date.year
                ):
                    final_batches[-1]['records'] += date_group['records']
                else:
                    final_batches += [date_group]

        # Give the name based on previously computed values
        for batch in final_batches:
            for move in batch['records']:
                move.name = batch['format'].format(**batch['format_values'])
                batch['format_values']['seq'] += 1
            batch['records']._compute_split_sequence()

        valid_records.filtered(lambda m: not m.name).name = '/'

    def submit_for_check(self):
        self.state = 'check'

    def submit_for_coo_approval(self):
        if self.journal_id:
            if self.journal_id.code in ('CPV', 'BPV', 'CRV', 'BRV'):
                self.state = 'coo approval'
            else:
                self.action_post()
        else:
            raise ValidationError('Select Journal')
        self.checked_uid = self.env.user
        self.checked_date = datetime.datetime.now()

    def reset_to_draft_from_check(self):
        self.state = 'draft'

    def submit_for_ceo_approval(self):
        self.state = 'ceo approval'
        self.coo_uid = self.env.user
        self.coo_date = datetime.datetime.now()

    def coo_reject(self):
        self.state = 'rejected'

    def coo_sent_in_check(self):
        self._get_last_sequence(lock=False)
        self.state = 'check'

    def button_approved(self):
        self.state = 'approved'
        self.ceo_uid = self.env.user
        self.ceo_date = datetime.datetime.now()

    def ceo_reject(self):
        self.state = 'rejected'

    def ceo_sent_to_coo(self):
        self.state = 'ceo approval'

    @api.depends('restrict_mode_hash_table', 'state')
    def _compute_show_reset_to_draft_button(self):
        for move in self:
            move.show_reset_to_draft_button = not move.restrict_mode_hash_table and move.state in (
                'posted', 'cancel', 'rejected')

    def action_post(self):
        self.post_date = datetime.datetime.now()
        self.post_uid = self.env.user
        if self.payment_id:
            self.payment_id.action_post()
        else:
            self._post(soft=False)
        return False
