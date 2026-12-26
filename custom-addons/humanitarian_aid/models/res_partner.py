from odoo import models, fields


class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_beneficiary = fields.Boolean(string='Отримувач допомоги')
    aid_request_count = fields.Integer(
        string='Кількість заявок',
        compute='_compute_aid_request_count',
    )

    def _compute_aid_request_count(self):
        for partner in self:
            partner.aid_request_count = self.env['humanitarian.request'].search_count(
                [('beneficiary_id', '=', partner.id)]
            )

    def action_view_aid_requests(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Заявки',
            'res_model': 'humanitarian.request',
            'view_mode': 'list,form',
            'domain': [('beneficiary_id', '=', self.id)],
        }
