from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests.common import SavepointCase


class TestKpdValidity(SavepointCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.user.company_id
        cls.company.write({'country_id': cls.env.ref('base.hr').id})

        cls.kpd = cls.env['l10n.hr.kpd'].create({
            'code': '99.99.99',
            'name': 'Test KPD validity',
            'level': '6',
            'date_start': '2027-01-01',
            'date_end': '2027-12-31',
        })

        Account = cls.env['account.account']
        cls.account = Account.create({
            'code': 'KPD-REV',
            'name': 'KPD Test Revenue',
            'user_type_id': cls.env.ref('account.data_account_type_revenue').id,
            'company_id': cls.company.id,
        })
        receivable = Account.create({
            'code': 'KPD-REC',
            'name': 'KPD Test Receivable',
            'user_type_id': cls.env.ref('account.data_account_type_receivable').id,
            'reconcile': True,
            'company_id': cls.company.id,
        })
        payable = Account.create({
            'code': 'KPD-PAY',
            'name': 'KPD Test Payable',
            'user_type_id': cls.env.ref('account.data_account_type_payable').id,
            'reconcile': True,
            'company_id': cls.company.id,
        })
        cls.journal = cls.env['account.journal'].create({
            'name': 'KPD Test Sale Journal',
            'code': 'KPDS',
            'type': 'sale',
            'company_id': cls.company.id,
        })
        cls.partner = cls.env['res.partner'].create({
            'name': 'KPD Test Customer',
            'property_account_receivable_id': receivable.id,
            'property_account_payable_id': payable.id,
        })

    def _create_invoice(self, date_invoice):
        return self.env['account.invoice'].create({
            'type': 'out_invoice',
            'partner_id': self.partner.id,
            'journal_id': self.journal.id,
            'company_id': self.company.id,
            'date_invoice': date_invoice,
        })

    def _add_kpd_line(self, invoice, kpd=None):
        line = self.env['account.invoice.line'].create({
            'invoice_id': invoice.id,
            'name': 'KPD test line',
            'account_id': self.account.id,
            'quantity': 1.0,
            'price_unit': 100.0,
        })
        line.write({'l10n_hr_kpd_id': (kpd or self.kpd).id})
        return line

    def test_is_valid_on_window(self):
        self.assertFalse(self.kpd._is_valid_on('2026-12-31'))
        self.assertTrue(self.kpd._is_valid_on('2027-01-01'))
        self.assertTrue(self.kpd._is_valid_on('2027-06-01'))
        self.assertTrue(self.kpd._is_valid_on('2027-12-31'))
        self.assertFalse(self.kpd._is_valid_on('2028-01-01'))

    def test_validity_warning_and_domain(self):
        self.assertIn(
            'not valid yet (valid from 2027-01-01)',
            self.kpd._l10n_hr_kpd_validity_warning('2026-12-31'),
        )
        self.assertFalse(self.kpd._l10n_hr_kpd_validity_warning('2027-06-01'))
        self.assertIn(
            'deprecated (valid until 2027-12-31)',
            self.kpd._l10n_hr_kpd_validity_warning('2028-01-01'),
        )
        self.assertEqual(
            self.env['l10n.hr.kpd']._l10n_hr_kpd_valid_domain('2027-06-01'),
            [
                ('type', '=', '6'),
                ('date_start', '<=', fields.Date.to_date('2027-06-01')),
                '|', ('date_end', '=', False), ('date_end', '>=', fields.Date.to_date('2027-06-01')),
            ],
        )
        found = self.env['l10n.hr.kpd'].search(
            self.env['l10n.hr.kpd']._l10n_hr_kpd_valid_domain('2027-06-01')
            + [('code', '=', self.kpd.code)]
        )
        self.assertIn(self.kpd, found)

    def test_name_get_display_suffix_with_context_date(self):
        name = self.kpd.with_context(l10n_hr_kpd_date='2026-12-31').name_get()[0][1]
        self.assertTrue(name.endswith(' (not valid yet - valid from 2027-01-01)'))
        name = self.kpd.with_context(l10n_hr_kpd_date='2027-06-01').name_get()[0][1]
        self.assertEqual(name, '99.99.99 - Test KPD validity')
        name = self.kpd.with_context(l10n_hr_kpd_date='2028-01-01').name_get()[0][1]
        self.assertTrue(name.endswith(' (deprecated - valid until 2027-12-31)'))

    def test_invoice_line_helper_fields_and_onchange_warning(self):
        invoice = self._create_invoice('2026-12-31')
        line = self._add_kpd_line(invoice)
        self.assertEqual(line.l10n_hr_kpd_reference_date, fields.Date.to_date('2026-12-31'))
        self.assertFalse(line.l10n_hr_kpd_is_valid_on_invoice)
        self.assertIn('not valid yet', line.l10n_hr_kpd_warning)
        result = line._onchange_l10n_hr_kpd_id_warning()
        self.assertIn('not valid yet', result['warning']['message'])

        invoice_valid = self._create_invoice('2027-06-01')
        line_valid = self._add_kpd_line(invoice_valid)
        self.assertTrue(line_valid.l10n_hr_kpd_is_valid_on_invoice)
        self.assertFalse(line_valid.l10n_hr_kpd_warning)
        self.assertFalse(line_valid._onchange_l10n_hr_kpd_id_warning())

    def test_invoice_posting_check_blocks_invalid_and_allows_historical(self):
        invalid_invoice = self._create_invoice('2028-01-01')
        self._add_kpd_line(invalid_invoice)
        with self.assertRaises(ValidationError) as error:
            invalid_invoice._l10n_hr_kpd_check_validity()
        message = str(error.exception)
        self.assertIn('99.99.99', message)
        self.assertIn('deprecated (valid until 2027-12-31)', message)
        self.assertIn('2028-01-01', message)

        with self.assertRaises(ValidationError):
            invalid_invoice.action_invoice_open()

        historical_invoice = self._create_invoice('2027-06-01')
        self._add_kpd_line(historical_invoice)
        historical_invoice._l10n_hr_kpd_check_validity()

    def test_non_hr_company_is_not_blocked(self):
        invoice = self._create_invoice('2028-01-01')
        self._add_kpd_line(invoice)
        self.company.write({'country_id': self.env.ref('base.us').id})
        invoice._l10n_hr_kpd_check_validity()
        self.company.write({'country_id': self.env.ref('base.hr').id})
