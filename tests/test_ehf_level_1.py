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
            "Potluck, please bring a dish you share.",
            "Sleeping arrangements",
            "Overnight stays available at The Light House: $100 per night, breakfast included. Let us know in the form if you'd like to stay.",
            "Secure your spot by e-Transfer to quanyin144@gmail.com .",
            "No refunds, but if you can’t make it, your spot carries over to the next course.",
            "Pay in full, pay half now and half at arrival, or pay the full amount at the door.",
            "Payment",
            "Pay in full $501.72 ($444 + HST)",
            "Half now, half at arrival $250.86 now ($222 + HST), $250.86 at arrival",
            "Pay full amount at the door Nothing to pay online. $501.72 ($444 + HST) at the door",
            "What dish are you bringing?",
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
        self.assertIn('name="payment" value="Pay full amount at the door"', self.html)
        self.assertIn('<strong>Potluck, please bring a dish you share.</strong>', self.html)
        self.assertNotIn("Potluck lunch", self.html)
        self.assertRegex(self.html, r'<label for="dish">What dish are you bringing\?</label>\s*<input id="dish" name="dish"')
        self.assertNotRegex(self.html, r'name="dish"[^>]*required')
        self.assertIn('id="dish-block"', self.html)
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

    def test_donation_door_and_dish(self):
        data = self.run_node(r"""
const don = E.buildRegistration(Object.assign({}, base, {attendance: '5th+ (by donation)', payment: ''}), false);
const donIgnored = E.buildRegistration(Object.assign({}, base, {attendance: '5th+ (by donation)', payment: 'Pay in full'}), false);
const door = E.buildRegistration(Object.assign({}, base, {payment: 'Pay full amount at the door', dish: 'Lentil salad'}), false);
const doorLater = E.buildRegistration(Object.assign({}, base, {attendance: '2nd ($222, 50% off)', payment: 'Pay full amount at the door'}), false);
const nodish = E.buildRegistration(base, false);
const waitDon = E.buildRegistration(Object.assign({}, base, {attendance: '5th+ (by donation)', payment: ''}), true);
const out = {PAYMENT: E.PAYMENT, don: don.payload, donR: don.record, donC: E.confirmation(don), donF: E.fallback(don),
  donIgnored: donIgnored.payload, door: door.payload, doorR: door.record, doorC: E.confirmation(door), doorF: E.fallback(door),
  doorLaterC: E.confirmation(doorLater), nodish: nodish.payload, nodishR: nodish.record, waitDon: waitDon.payload};
process.stdout.write(JSON.stringify(out));
""")
        self.assertEqual(data["PAYMENT"], ["Pay in full", "Half now, half at arrival", "Pay full amount at the door"])
        self.assertEqual(data["don"]["Payment choice"], "By donation")
        self.assertEqual(data["donIgnored"]["Payment choice"], "By donation")
        self.assertEqual(data["donR"]["payment"], "By donation")
        self.assertEqual(data["don"]["e-Transfer expected"], "By donation")
        self.assertEqual(data["donC"]["title"], "You\u2019re registered.")
        self.assertIn("by donation", " ".join(data["donC"]["lines"]))
        self.assertNotIn("e-Transfer to", " ".join(data["donC"]["lines"]))
        self.assertIn("Payment choice: By donation", data["donF"]["body"])
        self.assertEqual(data["door"]["Payment choice"], "Pay full amount at the door")
        self.assertEqual(data["door"]["e-Transfer expected"], "Nothing online, $501.72 at the door")
        self.assertEqual(data["door"]["Dish"], "Lentil salad")
        self.assertEqual(data["doorR"]["dish"], "Lentil salad")
        door_text = " ".join(data["doorC"]["lines"])
        self.assertIn("Nothing to pay online.", door_text)
        self.assertIn("$501.72", door_text)
        self.assertNotIn("Send your e-Transfer", door_text)
        self.assertIn("Payment choice: Pay full amount at the door", data["doorF"]["body"])
        self.assertIn("Dish: Lentil salad", data["doorF"]["body"])
        self.assertIn("We\u2019ll email you the amount", " ".join(data["doorLaterC"]["lines"]))
        self.assertEqual(data["nodish"]["Dish"], "None given")
        self.assertIn("Dish: None given", data["donF"]["body"])
        self.assertEqual(data["waitDon"]["Payment choice"], "None yet (waiting list)")

    def test_delivery_paths(self):
        data = self.run_node(r"""
(async () => {
  const calls = [];
  const mk = (plan) => async (url, opts) => {
    calls.push({url, ct: opts.headers['Content-Type'], body: opts.body});
    const step = plan.shift();
    if (step === 'throw') throw new TypeError('Failed to fetch');
    return {ok: step.ok !== false, json: async () => { if (step.html) throw new Error('not json'); return step.data; }};
  };
  const built = E.buildRegistration(base, false);
  const out = {};
  const run = async (name, url, plan) => {
    E.CONFIG.APPS_SCRIPT_URL = url;
    calls.length = 0;
    try { out[name] = {result: await E.send(built, mk(plan)), calls: calls.map(c => c.url)}; }
    catch (e) { out[name] = {error: String(e.message), calls: calls.map(c => c.url)}; }
    out[name].cts = calls.map(c => c.ct);
    out[name].bodies = calls.map(c => c.body);
  };
  await run('noScript', '', [{data: {success: 'true'}}]);
  await run('scriptOk', 'https://script.google.com/macros/s/X/exec', [{data: {ok: true, confirmationSent: true}}]);
  await run('scriptDown', 'https://script.google.com/macros/s/X/exec', ['throw', {data: {success: 'true'}}]);
  await run('scriptRejects', 'https://script.google.com/macros/s/X/exec', [{data: {ok: false}}, {data: {success: true}}]);
  await run('bothDown', 'https://script.google.com/macros/s/X/exec', ['throw', {html: true, ok: false}]);
  await run('challengeOnly', '', [{html: true, ok: false}]);
  out.doneC = E.confirmation(built, {confirmationSent: true});
  out.noC = E.confirmation(built, {confirmationSent: false});
  process.stdout.write(JSON.stringify(out));
})();
""")
        script = "https://script.google.com/macros/s/X/exec"
        fs = "https://formsubmit.co/ajax/" + TO
        self.assertEqual(data["noScript"]["calls"], [fs])
        self.assertEqual(data["scriptOk"]["calls"], [script])
        self.assertEqual(data["scriptOk"]["cts"], ["text/plain;charset=utf-8"])
        self.assertTrue(data["scriptOk"]["result"]["confirmationSent"])
        record = json.loads(data["scriptOk"]["bodies"][0])
        self.assertEqual(record["name"], "Sample Guest")
        self.assertEqual(record["payment"], "Pay in full")
        self.assertEqual(record["dish"], "")
        self.assertTrue(record["id"])
        self.assertEqual(data["scriptDown"]["calls"], [script, fs])
        self.assertEqual(data["scriptDown"]["result"]["via"], "formsubmit")
        self.assertEqual(data["scriptRejects"]["calls"], [script, fs])
        self.assertIn("error", data["bothDown"])
        self.assertIn("error", data["challengeOnly"])
        self.assertIn("We\u2019ve emailed you a confirmation.", data["doneC"]["lines"])
        self.assertNotIn("We\u2019ve emailed you a confirmation.", data["noC"]["lines"])
        self.assertEqual(json.loads(data["scriptDown"]["bodies"][1])["Submission ID"], record["id"])

    def test_apps_script_backend(self):
        code = (ROOT / "ehf-level-1-backend" / "Code.gs").read_text(encoding="utf-8")
        self.assertNotIn("Master Lee", code)
        script = r"""
const fs = require('fs');
const vm = require('vm');
const ctx = {};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), ctx);
const base = {id: 'abc1', name: 'Sample Guest', email: 'guest@example.com', phone: '(905) 555-0100', city: 'Caledon East',
  attendance: 'First time ($444)', overnight: '1 night', payment: 'Pay in full', expected: '$501.72 in full',
  reference: 'Sample Guest EHF Level 1', dish: 'Lentil salad', questions: 'Is there parking?'};
function services(opts) {
  opts = opts || {};
  const rows = [];
  const sent = [];
  const store = opts.store || {};
  return {rows, sent, svc: {
    sheet: {
      getLastRow: () => rows.length,
      appendRow: (r) => rows.push(r),
      setFrozenRows: () => {},
      getRange: (row, col, nrows, ncols) => ({
        getValues: () => rows.slice(row - 1, row - 1 + nrows).map(r => r.slice(col - 1, col - 1 + ncols)),
        setValues: (v) => { for (let i = 0; i < ncols; i++) rows[row - 1][col - 1 + i] = v[0][i]; }
      })
    },
    mail: {getRemainingDailyQuota: () => opts.quota == null ? 90 : opts.quota,
      sendEmail: (m) => { if (opts.failTo && m.to === opts.failTo) throw new Error('mail'); sent.push(m); }},
    cache: {get: (k) => store[k] || null, put: (k, v) => { store[k] = v; }},
    now: () => new Date('2027-01-02T15:00:00Z'),
    format: () => 'Sat Jan 2, 2027, 10:00 AM'
  }};
}
const out = {};
let s = services();
out.first = ctx.handleRegistration_(base, s.svc);
out.firstRows = JSON.parse(JSON.stringify(s.rows)); out.firstSent = JSON.parse(JSON.stringify(s.sent));
out.dup = ctx.handleRegistration_(base, s.svc); out.dupRows = s.rows.length; out.dupSent = s.sent.length;
out.cool = ctx.handleRegistration_(Object.assign({}, base, {id: 'abc2'}), s.svc); out.coolRows = s.rows.map(r => r[r.length - 1]); out.coolSent = s.sent.length;
const w = services();
out.wait = ctx.handleRegistration_(Object.assign({}, base, {waitlist: true, payment: 'None yet (waiting list)'}), w.svc);
out.waitSent = w.sent.map(m => m.to); out.waitRow = w.rows[1];
const d = services();
out.don = ctx.handleRegistration_(Object.assign({}, base, {attendance: '5th+ (by donation)', payment: 'By donation', expected: 'By donation', dish: ''}), d.svc);
out.donConfirm = d.sent.find(m => m.to === 'guest@example.com').body;
const f = services({failTo: 'guest@example.com'});
out.failC = ctx.handleRegistration_(base, f.svc); out.failRow = f.rows[1].slice(-2);
const q = services({quota: 1});
out.quota = ctx.handleRegistration_(base, q.svc); out.quotaRows = q.rows.length; out.quotaSent = q.sent.length;
out.bad = [ctx.handleRegistration_(Object.assign({}, base, {email: 'nope'}), services().svc), ctx.handleRegistration_(Object.assign({}, base, {name: ''}), services().svc)];
const inj = services();
ctx.handleRegistration_(Object.assign({}, base, {name: 'Eve\r\nBcc: x@y.z'}), inj.svc);
out.injSubjects = inj.sent.map(m => m.subject);
process.stdout.write(JSON.stringify(out));
"""
        out = json.loads(subprocess.run([NODE, "-e", script, str(ROOT / "ehf-level-1-backend" / "Code.gs")],
                                        check=True, capture_output=True, text=True).stdout)
        self.assertEqual(out["first"], {"ok": True, "confirmationSent": True})
        header, row = out["firstRows"]
        self.assertEqual(len(header), len(row))
        self.assertEqual(row[-2:], ["Sent", "Sent"])
        mails = {m["to"]: m for m in out["firstSent"]}
        owner, guest = mails[TO], mails["guest@example.com"]
        for fact in ("Name: Sample Guest", "Email: guest@example.com", "Phone: (905) 555-0100", "Town/city: Caledon East",
                     "Price level: First time ($444)", "Overnight stay: 1 night", "Payment choice: Pay in full",
                     "Dish: Lentil salad", "Questions: Is there parking?", "e-Transfer expected: $501.72 in full"):
            self.assertIn(fact, owner["body"], fact)
        self.assertEqual(owner["replyTo"], "guest@example.com")
        self.assertEqual(guest["subject"], "You're registered for EHF Level 1")
        self.assertEqual(guest["replyTo"], TO)
        expected = "\n".join([
            "You're registered, we'll see you soon.",
            "",
            "EHF Level 1 Certification Course, January 16\u201317, 2027",
            "The Light House, 15606 The Gore Rd, Caledon East",
            "",
            "Class starts at 9 AM sharp on Saturday and runs until 3:30 PM, with the same schedule on Sunday. Please arrive half an hour early.",
            "",
            "Wear comfy clothes.",
            "",
            "Here's what you submitted:",
            "Name: Sample Guest",
            "Price level: First time ($444)",
            "Payment: Pay in full",
            "Overnight stay: 1 night",
            "Dish: Lentil salad",
            "Questions: Is there parking?",
            "",
            "See you there,",
            "Carl",
            "EHF Holistic Services Canada",
        ])
        self.assertEqual(guest["body"], expected)
        self.assertEqual(out["dup"]["duplicate"], True)
        self.assertEqual((out["dupRows"], out["dupSent"]), (2, 2))
        self.assertTrue(out["cool"]["ok"] and not out["cool"]["confirmationSent"])
        self.assertIn("Skipped (repeat within 10 minutes)", out["coolRows"][-1])
        self.assertEqual(out["waitSent"], [TO])
        self.assertEqual(out["waitRow"][-1], "Not needed (waiting list)")
        self.assertIn("Payment: By donation", out["donConfirm"])
        self.assertIn("Dish: None given", out["donConfirm"])
        self.assertTrue(out["failC"]["ok"])
        self.assertEqual(out["failRow"], ["Sent", "Failed"])
        self.assertEqual((out["quota"]["ok"], out["quotaRows"], out["quotaSent"]), (True, 2, 0))
        self.assertEqual([b["error"] for b in out["bad"]], ["bad_email", "missing_name"])
        for subject in out["injSubjects"]:
            self.assertNotIn("\n", subject)


if __name__ == "__main__":
    unittest.main()
