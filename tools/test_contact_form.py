#!/usr/bin/env python3
"""Playwright regression test for the static contact form (no third-party service).

Run from repo root: python3 tools/test_contact_form.py
"""
import unittest
from pathlib import Path
from urllib.parse import unquote

from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parent.parent
PAGES = {
    'en': 'contact/index.html',
    'cn': 'cn/contact/index.html',
    'ru': 'ru/contact/index.html',
}
INIT = """
window.__clipboard = null;
Object.defineProperty(navigator, 'clipboard', {
  configurable: true,
  value: {writeText: function (text) {
    window.__clipboard = String(text);
    return Promise.resolve();
  }}
});
"""


class TestContactForm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def open(self, rel):
        ctx = self.browser.new_context(viewport={'width': 1440, 'height': 900})
        page = ctx.new_page()
        page.add_init_script(INIT)
        page.goto((REPO / rel).resolve().as_uri())
        page.wait_for_load_state('load')
        return ctx, page

    def test_no_third_party_form_endpoint(self):
        for rel in PAGES.values():
            raw = (REPO / rel).read_text(encoding='utf-8')
            for bad in ('formspree', 'netlify', 'web3forms', 'formsubmit', 'action="http'):
                self.assertNotIn(bad, raw.lower(), f'{rel} contains {bad}')

    def test_all_languages_have_explicit_email_and_copy_buttons(self):
        labels = {'en': ('Copy email', 'Copy inquiry'),
                  'cn': ('复制邮箱', '复制询盘'),
                  'ru': ('Скопировать email', 'Скопировать запрос')}
        for lang, rel in PAGES.items():
            ctx, page = self.open(rel)
            try:
                self.assertTrue(page.locator('a[href^="mailto:bd@summed-medtech.com"]').first.is_visible())
                copy_email = page.locator('#copy-email')
                copy_inq = page.locator('#cf-copy')
                self.assertTrue(copy_email.is_visible(), rel)
                self.assertTrue(copy_inq.is_visible(), rel)
                self.assertIn(labels[lang][0], copy_email.inner_text())
                self.assertIn(labels[lang][1], copy_inq.inner_text())
                self.assertIsNone(page.locator('#contact-form').get_attribute('action'))
            finally:
                ctx.close()

    def test_localized_payload_labels(self):
        expected = {
            'en': ('Program inquiry', 'Name:', 'Company:', 'Email:', 'Message:'),
            'cn': ('项目咨询', '姓名:', '公司:', '邮箱:', '留言:'),
            'ru': ('Запрос по программе', 'Имя:', 'Компания:', 'Email:', 'Сообщение:'),
        }
        for lang, rel in PAGES.items():
            ctx, page = self.open(rel)
            try:
                payload = page.evaluate("""() => composeContactPayload({
                  name: 'Alice', company: 'Acme', email: 'alice@example.com', message: 'Hello'
                })""")
                self.assertTrue(payload['subject'].startswith(expected[lang][0]), (lang, payload['subject']))
                for label in expected[lang][1:]:
                    self.assertIn(label, payload['body'], (lang, label))
            finally:
                ctx.close()

    def test_copy_email_copies_visible_address(self):
        ctx, page = self.open(PAGES['en'])
        try:
            page.locator('#copy-email').click()
            page.wait_for_function('window.__clipboard !== null')
            self.assertEqual(page.evaluate('window.__clipboard'), 'bd@summed-medtech.com')
            self.assertIn('Copied', page.locator('#copy-status').inner_text())
        finally:
            ctx.close()

    def test_copy_inquiry_copies_subject_and_body(self):
        ctx, page = self.open(PAGES['en'])
        try:
            page.fill('#cf-name', 'Alice Zhang')
            page.fill('#cf-company', 'Acme Pharma')
            page.fill('#cf-email', 'alice@example.com')
            page.fill('#cf-message', 'Need a disposable pen for a biologic.')
            page.locator('#cf-copy').click()
            page.wait_for_function('window.__clipboard !== null')
            text = page.evaluate('window.__clipboard')
            self.assertIn('Subject: Program inquiry — Acme Pharma', text)
            self.assertIn('Name: Alice Zhang', text)
            self.assertIn('Company: Acme Pharma', text)
            self.assertIn('Email: alice@example.com', text)
            self.assertIn('Message: Need a disposable pen for a biologic.', text)
            self.assertIn('Copied', page.locator('#cf-copy-status').inner_text())
        finally:
            ctx.close()

    def test_mailto_prefills_subject_and_body(self):
        ctx, page = self.open(PAGES['en'])
        try:
            href = page.evaluate("""() => composeContactMailto({
              name: 'Alice Zhang', company: 'Acme Pharma',
              email: 'alice@example.com', message: 'Need a disposable pen.'
            })""")
            self.assertTrue(href.startswith('mailto:bd@summed-medtech.com?subject='), href)
            decoded = unquote(href)
            self.assertIn('subject=Program inquiry — Acme Pharma', decoded)
            self.assertIn('Name: Alice Zhang', decoded)
            self.assertIn('Company: Acme Pharma', decoded)
            self.assertIn('Email: alice@example.com', decoded)
            self.assertIn('Message: Need a disposable pen.', decoded)
        finally:
            ctx.close()


if __name__ == '__main__':
    unittest.main(verbosity=2)
