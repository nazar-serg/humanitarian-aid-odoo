from odoo.tests.common import TransactionCase, tagged
from odoo.exceptions import UserError, ValidationError

@tagged('post_install', '-at_install')
class TestDelivery(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.env['humanitarian.product'].create(
            {'name': 'Тест-вода', 'stock_qty': 100})
        cls.issuer = cls.env['res.users'].create({
            'name': 'Test Issuer',
            'login': 'test_issuer',
            'groups_id': [(6, 0, [
                cls.env.ref('base.group_user').id,
                cls.env.ref('humanitarian_aid.group_humanitarian_issuer').id,
            ])],
        })

    def _make_request(self, quantities):
        request = self.env['humanitarian.request'].with_user(self.issuer).create({
            'name': 'Тест',
            'line_ids': [
                (0, 0, {'product_id': self.product.id, 'quantity': q})
                for q in quantities
            ],
        })
        request.state = 'approved'
        return request

    def test_deliver_reduces_stock(self):
        request = self._make_request([70, 20])
        request.with_user(self.issuer).action_deliver()
        self.assertEqual(self.product.stock_qty, 10)
        self.assertEqual(request.state, 'delivered')
        self.assertEqual(request.delivered_by, self.issuer)

    def test_deliver_fails_when_sum_exceeds_stock(self):
        request = self._make_request([70, 70])
        with self.assertRaises(UserError):
            request.with_user(self.issuer).action_deliver()
        self.assertEqual(self.product.stock_qty, 100)
        self.assertEqual(request.state, 'approved')

    def test_reset_returns_stock(self):
        request = self._make_request([70, 20])
        request.with_user(self.issuer).action_deliver()
        request.with_user(self.issuer).action_reset()
        self.assertEqual(self.product.stock_qty, 100)
        self.assertEqual(request.state, 'draft')
        self.assertFalse(request.delivered_by)

    def test_zero_quantity_is_rejected(self):
        with self.assertRaises(ValidationError):
            self._make_request([0])

    def test_deliver_writes_move(self):
        request = self._make_request([70, 20])
        request.with_user(self.issuer).action_deliver()
        moves = self.env['humanitarian.stock.move'].search([('request_id', '=', request.id)])
        self.assertEqual(len(moves), 1)
        self.assertEqual(moves.quantity, 90)
        self.assertEqual(moves.move_type, 'out')

    def test_reset_writes_return_move(self):
        request = self._make_request([70, 20])
        request.with_user(self.issuer).action_deliver()
        request.with_user(self.issuer).action_reset()
        moves = self.env['humanitarian.stock.move'].search([('request_id', '=', request.id)])
        self.assertEqual(len(moves), 2)
        back = moves.filtered(lambda m: m.move_type == 'in')
        self.assertEqual(back.quantity, 90)

    def test_delivery_act_renders(self):
        request = self._make_request([70, 20])
        request.with_user(self.issuer).action_deliver()
        html, _ = self.env['ir.actions.report']._render_qweb_html(
            'humanitarian_aid.report_delivery_act', request.ids
        )
        text = html.decode()
        self.assertIn(request.number, text)
        self.assertIn('Тест-вода', text)
