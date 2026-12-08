#!/usr/bin/env python3
"""Checks for the EHF Level 1 registration page."""

import json
import re
import subprocess
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "ehf-level-1"
CANONICAL = "https://caroo-surrender.github.io/ai-for-beginners/ehf-level-1/"
TO = "quanyin144@gmail.com"
NODE = "/exec-daemon/node"
OLD_SUBHEAD = "A 2-day hands-on introduction to EHF energy work"

UNTOUCHED = [
    "index.html",
    "advanced",
    "december-4-2026",
    "december-5-2026",
    "december-11-2026",
    "december-12-2026",
    "scripts",
]


def plain_html(html):
    text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text)


class EhfLevel1Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (PAGE / "index.html").read_text(encoding="utf-8")
        cls.script = (PAGE / "register.js").read_text(encoding="utf-8")
        cls.page = plain_html(cls.html)

    def test_existing_pages_untouched(self):
        result = subprocess.run(
            ["git", "diff", "--exit-code", "main", "--", *UNTOUCHED],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_required_copy(self):
        for fact in (
            "Energy Healing Facilitation",
            "EHF Level 1",
            "EHF Level 1 Certification Course",
            "January 16–17, 2027",
            "The Light House, 15606 The Gore Rd, Caledon East, ON L7C 3E5",
            "$444",
            "CAD",
            "Last time at this price",
            "1st time",
            "2nd time",
            "50% off ($222)",
            "3rd time",
            "$111",
            "4th time",
            "$55",
            "5th time and beyond",
            "by donation",
            "12 maximum, any combination of 12 total paying people.",
            "Complete the Quan Yin Virtual Classes (online) first.",
            "Potluck lunch: please bring a dish to share.",
            "Sleeping arrangements",
            "Overnight stays available at The Light House: $100 per night, breakfast included. Let us know in the form if you'd like to stay.",
            "Secure your spot by e-Transfer to quanyin144@gmail.com .",
            "No refunds, but if you can’t make it, your spot carries over to the next course.",
            "Pay in full or pay half now and half at arrival.",
            "Payment",
            "Pay in full $501.72 ($444 + HST)",
            "Half now, half at arrival $250.86 now ($222 + HST), $250.86 at arrival",
            "EHF Holistic Services Canada Inc.",
            "More information about the EHF program",
        ):
            self.assertIn(fact, self.page, fact)

    def test_meta_and_images(self):
        self.assertIn("<title>EHF Level 1</title>", self.html)
        self.assertIn(f'rel="canonical" href="{CANONICAL}"', self.html)
        self.assertIn("EHF Level 1 Certification Course", self.html)
        self.assertNotIn(OLD_SUBHEAD, self.html)
        self.assertNotIn(OLD_SUBHEAD, self.script)
        desc = re.search(r'name="description" content="([^"]+)"', self.html).group(1)
        og = re.search(r'property="og:description" content="([^"]+)"', self.html).group(1)
        self.assertIn("EHF Level 1 Certification Course", desc)
        self.assertIn("EHF Level 1 Certification Course", og)
        self.assertNotIn(OLD_SUBHEAD, desc)
        self.assertNotIn(OLD_SUBHEAD, og)
        image = "https://caroo-surrender.github.io/ai-for-beginners/ehf-level-1/img/class.webp"
        self.assertIn(f'property="og:image" content="{image}"', self.html)
        self.assertIn('src="img/logo.png"', self.html)
        self.assertNotIn("caroo.jpg", self.html)
        self.assertIn('src="img/class.webp"', self.html)
        without_site_urls = re.sub(r"https://caroo-surrender\.github\.io\S*", " ", self.html, flags=re.I)
        self.assertIsNone(re.search(r"caroo|karoo", without_site_urls, flags=re.I))
        self.assertIn('href="https://ehfpath.com"', self.html)
        script_without_urls = re.sub(r"https://caroo-surrender\.github\.io\S*", " ", self.script, flags=re.I)
        self.assertIsNone(re.search(r"caroo|karoo", script_without_urls, flags=re.I))
        self.assertNotIn("Facilitator:", self.script)
        self.assertNotIn("date to be confirmed", self.html)
        # mailto is only the email fallback shown when the form service fails
        self.assertNotIn("mailto:", self.html)
        self.assertEqual(self.script.count('"mailto:"'), 1)
        self.assertNotIn("carl.e.nissen", self.html + self.script)
        self.assertNotIn("Online payment is being set up", self.html)
        self.assertNotIn("location to be confirmed", self.html)
        self.assertNotIn("location to be confirmed", self.script)
        self.assertNotIn("Details coming soon", self.html)
        self.assertNotIn("Limited to 12", self.html)
        self.assertNotIn("10 spots for new students", self.html)
        self.assertNotIn("2 teachers", self.html)
        self.assertNotIn("paying spots", self.html)
        self.assertIsNone(re.search(r"AI for Beginners", self.html, flags=re.I))
        self.assertIsNone(re.search(r"AI for Beginners", self.script, flags=re.I))
        self.assertIn('property="og:title" content="EHF Level 1"', self.html)
        self.assertEqual(self.page.count("(TBD)"), 0)
        self.assertIn(
            "https://www.google.com/maps/search/?api=1&amp;query=The+Light+House+15606+The+Gore+Rd+Caledon+East+ON+L7C+3E5",
            self.html,
        )

    def test_banned_words(self):
        blob = self.html + "\n" + self.script
        for pattern in (
            r"Master Lee",
            r"\bcure\w*",
            r"\btreat\w*",
            r"\bguarantee",
            r"\bSquare\b",
            r"\bstripe\b",
            r"\bpaypal\b",
            r"psycholog",
            r"Jinna",
            r"Carl Nissen",
            r"a quarter",
        ):
            self.assertIsNone(re.search(pattern, blob, flags=re.I), pattern)

    def test_form_fields(self):
        self.assertIn('id="reg"', self.html)
        self.assertIn('name="name" required', self.html)
        self.assertIn('name="email"', self.html)
        self.assertIn('type="email"', self.html)
        self.assertIn('name="phone"', self.html)
        self.assertIn('name="city"', self.html)
        self.assertIn('name="questions"', self.html)
        self.assertIn('name="payment" value="Pay in full" required', self.html)
        self.assertIn('name="payment" value="Half now, half at arrival"', self.html)
        self.assertIn('name="overnight" value="No" required', self.html)
        self.assertIn('name="overnight" value="1 night"', self.html)
        self.assertIn('name="overnight" value="2 nights"', self.html)
        self.assertIn("Overnight stay?", self.page)
        for value in (
            "First time ($444)",
            "2nd ($222, 50% off)",
            "3rd ($111)",
            "4th ($55)",
            "5th+ (by donation)",
        ):
            self.assertIn(f'value="{value}"', self.html)
        self.assertIn("First time", self.page)
        for label in ("2nd", "3rd", "4th", "5th+"):
            self.assertIn(label, self.page)
        self.assertNotRegex(self.html, r'name="questions"[^>]*required')

    def run_node(self, body):
        script = r"""
const fs = require('fs');
const vm = require('vm');
const context = {};
context.globalThis = context;
vm.createContext(context);
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), context);
const E = context.EhfLevel1;
const base = {name: 'Sample Guest', email: 'guest@example.com', phone: '(905) 555-0100',
  city: 'Caledon East', attendance: 'First time ($444)', overnight: '1 night',
  payment: 'Pay in full', questions: 'Is there parking?'};
""" + body
        result = subprocess.run([NODE, "-e", script, str(PAGE / "register.js")], check=True, capture_output=True, text=True)
        return json.loads(result.stdout)

    def test_registration_payload_and_confirmation(self):
        data = self.run_node(r"""
const full = E.buildRegistration(base, false);
const half = E.buildRegistration(Object.assign({}, base, {payment: 'Half now, half at arrival'}), false);
const later = E.buildRegistration(Object.assign({}, base, {attendance: '3rd ($111)'}), false);
const wait = E.buildRegistration(Object.assign({}, base, {payment: ''}), true);
const nopay = E.buildRegistration(Object.assign({}, base, {payment: ''}), false);
const bad = E.buildRegistration(Object.assign({}, base, {phone: '123'}), false);
process.stdout.write(JSON.stringify({
  endpoint: E.ENDPOINT, full: full.payload, fullC: E.confirmation(full), halfC: E.confirmation(half),
  laterC: E.confirmation(later), waitP: wait.payload, waitC: E.confirmation(wait),
  nopay: nopay.error, bad: bad.error}));
""")
        self.assertEqual(data["endpoint"], "https://formsubmit.co/ajax/" + TO)
        p = data["full"]
        self.assertEqual(p["Name"], "Sample Guest")
        self.assertEqual(p["Email"], "guest@example.com")
        self.assertEqual(p["Phone"], "(905) 555-0100")
        self.assertEqual(p["Town/city"], "Caledon East")
        self.assertEqual(p["Attendance"], "First time ($444)")
        self.assertEqual(p["Overnight stay"], "1 night")
        self.assertEqual(p["Payment choice"], "Pay in full")
        self.assertEqual(p["Questions"], "Is there parking?")
        self.assertEqual(p["When"], "January 16\u201317, 2027")
        self.assertEqual(p["e-Transfer reference"], "Sample Guest EHF Level 1")
        self.assertEqual(p["_captcha"], "false")
        self.assertEqual(data["fullC"]["title"], "You\u2019re registered.")
        full_text = " ".join(data["fullC"]["lines"])
        self.assertIn("Send your e-Transfer to quanyin144@gmail.com to secure your spot.", full_text)
        self.assertIn("$501.72", full_text)
        self.assertIn("Reference: Sample Guest EHF Level 1", full_text)
        self.assertIn("No refunds, but if you can\u2019t make it, your spot carries over to the next course.", full_text)
        half_text = " ".join(data["halfC"]["lines"])
        self.assertIn("$250.86", half_text)
        self.assertIn("due at arrival", half_text)
        self.assertNotIn("$501.72", half_text)
        self.assertIn("We\u2019ll email you the amount", " ".join(data["laterC"]["lines"]))
        self.assertEqual(data["waitP"]["Type"], "WAITING LIST (next course)")
        self.assertEqual(data["waitC"]["title"], "You\u2019re on the waiting list.")
        wait_text = " ".join(data["waitC"]["lines"])
        self.assertIn("No payment yet. We\u2019ll contact you.", wait_text)
        self.assertIn("about one month later, date to be confirmed", wait_text)
        self.assertNotIn("e-Transfer to", wait_text)
        self.assertIn("pay", data["nopay"].lower())
        self.assertIn("phone", data["bad"].lower())

    def test_email_fallback(self):
        data = self.run_node(r"""
const full = E.buildRegistration(base, false);
const half = E.buildRegistration(Object.assign({}, base, {payment: 'Half now, half at arrival'}), false);
const later = E.buildRegistration(Object.assign({}, base, {attendance: '3rd ($111)'}), false);
const wait = E.buildRegistration(Object.assign({}, base, {payment: ''}), true);
const out = {};
for (const [k, b] of Object.entries({full, half, later, wait})) {
  const f = E.fallback(b);
  const u = new URL(f.href);
  out[k] = {to: u.pathname, subject: u.searchParams.get('subject'), body: u.searchParams.get('body'), lead: f.lead, button: f.button, steps: f.steps};
}
process.stdout.write(JSON.stringify(out));
""")
        for key in ("full", "half", "later", "wait"):
            self.assertEqual(data[key]["to"], TO, key)
        self.assertEqual(data["full"]["subject"], "EHF Level 1 registration")
        self.assertEqual(data["full"]["lead"], "Our form is busy. Tap below to send your registration by email.")
        for fact in ("Name: Sample Guest", "Email: guest@example.com", "Phone: (905) 555-0100",
                     "Price level: First time ($444)", "Payment choice: Pay in full", "Amount: $501.72"):
            self.assertIn(fact, data["full"]["body"], fact)
        self.assertIn("Payment choice: Half now, half at arrival", data["half"]["body"])
        self.assertIn("Amount: $250.86 now, $250.86 at arrival", data["half"]["body"])
        self.assertIn("Amount: To be confirmed", data["later"]["body"])
        steps = " ".join(data["full"]["steps"])
        self.assertIn("Send your e-Transfer to quanyin144@gmail.com to secure your spot.", steps)
        self.assertIn("Amount to send: $501.72.", steps)
        self.assertIn("Reference: Sample Guest EHF Level 1", steps)
        self.assertIn("No refunds, but if you can\u2019t make it, your spot carries over to the next course.", steps)
        self.assertIn("Amount to send now: $250.86. The other $250.86 is due at arrival.", " ".join(data["half"]["steps"]))
        self.assertEqual(data["wait"]["subject"], "EHF Level 1 waiting list")
        self.assertEqual(data["wait"]["button"], "Send my waiting list by email")
        self.assertNotIn("Payment choice", data["wait"]["body"])
        self.assertIn("No payment yet.", " ".join(data["wait"]["steps"]))
        self.assertIn('id="fallback"', self.html)
        self.assertIn('id="fallback-mail"', self.html)
        self.assertNotIn("Sorry", self.script)

    def test_copy_rules(self):
        import re as _re
        texts = []
        for m in _re.finditer(r'"((?:[^"\\]|\\.)*)"', self.script):
            texts.append(m.group(1))
        texts.append(plain_html(self.html))
        for t in texts:
            for sentence in _re.split(r"[.!?]", t):
                self.assertLess(len(_re.findall(r"\band\b", sentence, flags=_re.I)), 2, sentence)

    def test_config_constants(self):
        data = self.run_node(r"process.stdout.write(JSON.stringify(E.CONFIG));")
        self.assertEqual(data["SEATS_MAX"], 12)
        self.assertEqual(data["SEATS_TAKEN"], 0)
        self.assertEqual(data["PAY_FULL_AMOUNT"], "$501.72")
        self.assertEqual(data["PAY_HALF_AMOUNT"], "$250.86")
        self.assertEqual(data["PAY_HALF_BALANCE"], "$250.86")
        self.assertEqual(data["NEXT_COURSE"], "about one month later, date to be confirmed")
        self.assertEqual(data["ETRANSFER_TO"], TO)

    def test_images_are_compact_and_have_no_exif(self):
        expected = {
            "logo.png": (1100, 495),
            "caroo.jpg": (720, 850),
            "class.webp": (1400, 1050),
        }
        for name, size in expected.items():
            path = PAGE / "img" / name
            self.assertTrue(path.is_file(), name)
            self.assertLess(path.stat().st_size, 180_000, name)
            with Image.open(path) as image:
                self.assertEqual(image.size, size, name)
                self.assertEqual(len(image.getexif() or []), 0, name)
                self.assertNotIn("exif", {key.lower() for key in image.info})


if __name__ == "__main__":
    unittest.main()
