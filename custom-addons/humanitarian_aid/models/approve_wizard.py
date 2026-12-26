from odoo import models, fields, api
from odoo.exceptions import UserError


class ApproveWizard(models.TransientModel):
    _name = 'humanitarian.approve.wizard'
    _description = 'Масове схвалення заявок'

    request_ids = fields.Many2many('humanitarian.request', string='Заявки')
    comment = fields.Text(string='Коментар')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if self.env.context.get('active_model') == 'humanitarian.request':
            res['request_ids'] = [(6, 0, self.env.context.get('active_ids', []))]
        return res

    def action_confirm(self):
        drafts = self.request_ids.filtered(lambda r: r.state == 'draft')
        if not drafts:
            raise UserError('Серед вибраних немає заявок у статусі «Чернетка».')
        drafts.action_approve()
        if self.comment:
            for rec in drafts:
                rec.message_post(body=self.comment)
        return {'type': 'ir.actions.act_window_close'}
