(function (root) {
  "use strict";

  /* ---- Settings Carl can change. Edit only this block. ---- */
  var CONFIG = {
    SEATS_MAX: 12,
    SEATS_TAKEN: 0,                                  // set to 12 to switch the page to the waiting list
    NEXT_COURSE: "about one month later, date to be confirmed",
    ETRANSFER_TO: "quanyin144@gmail.com",
    COURSE_DATES: "January 16\u201317, 2027",
    PAY_FULL_AMOUNT: "$501.72",                      // $444 + HST
    PAY_HALF_AMOUNT: "$250.86",                      // $222 + HST, due now
    PAY_HALF_BALANCE: "$250.86",                     // due at arrival
    REFUND_LINE: "No refunds, but if you can\u2019t make it, your spot carries over to the next course."
  };
  /* ---- End of settings. ---- */

  var CANONICAL = "https://caroo-surrender.github.io/ai-for-beginners/ehf-level-1/";
  var ENDPOINT = "https://formsubmit.co/ajax/" + CONFIG.ETRANSFER_TO;
  var WHERE = "The Light House, 15606 The Gore Rd, Caledon East, ON L7C 3E5";
  var FIRST_TIME = "First time ($444)";
  var ATTENDANCE = [
    FIRST_TIME,
    "2nd ($222, 50% off)",
    "3rd ($111)",
    "4th ($55)",
    "5th+ (by donation)"
  ];
  var OVERNIGHT = ["No", "1 night", "2 nights"];
  var PAY_FULL = "Pay in full";
  var PAY_HALF = "Half now, half at arrival";
  var PAYMENT = [PAY_FULL, PAY_HALF];

  function isWaitlist() {
    return CONFIG.SEATS_TAKEN >= CONFIG.SEATS_MAX;
  }

  function clean(value, max) {
    var text = String(value == null ? "" : value).replace(/[\r\n]+/g, " ").replace(/\s+/g, " ").trim();
    if (max && text.length > max) text = text.slice(0, max).trim();
    return text;
  }

  function digits(value) {
    return clean(value, 32).replace(/\D/g, "");
  }

  // Money shown after submit. Only the first-time price is set in the settings above.
  function amountDue(attendance, payment) {
    if (attendance !== FIRST_TIME) return null;
    if (payment === PAY_HALF) return { now: CONFIG.PAY_HALF_AMOUNT, later: CONFIG.PAY_HALF_BALANCE };
    return { now: CONFIG.PAY_FULL_AMOUNT, later: null };
  }

  function buildRegistration(input, waitlist) {
    if (waitlist === undefined) waitlist = isWaitlist();
    var name = clean(input.name, 60);
    var email = clean(input.email, 80);
    var phone = clean(input.phone, 32);
    var city = clean(input.city, 48);
    var attendance = clean(input.attendance, 40);
    var overnight = clean(input.overnight, 12);
    var payment = clean(input.payment, 40);
    var questions = clean(input.questions, 200);

    if (!name) return { error: "Enter your full name." };
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return { error: "Enter your email." };
    var phoneDigits = digits(phone);
    if (phoneDigits.length < 7 || phoneDigits.length > 15) return { error: "Enter a phone number." };
    if (city.length < 2) return { error: "Enter your town or city." };
    if (ATTENDANCE.indexOf(attendance) === -1) {
      return { error: "Choose first time, 2nd, 3rd, 4th, or 5th+." };
    }
    if (OVERNIGHT.indexOf(overnight) === -1) {
      return { error: "Choose No, 1 night, or 2 nights for the overnight stay." };
    }
    if (!waitlist && PAYMENT.indexOf(payment) === -1) {
      return { error: "Choose how you would like to pay." };
    }

    var due = waitlist ? null : amountDue(attendance, payment);
    var kind = waitlist ? "WAITING LIST (next course)" : "REGISTRATION";
    var fields = {
      "Type": kind,
      "Course": "EHF Level 1 Certification Course",
      "When": waitlist ? "Next course: " + CONFIG.NEXT_COURSE : CONFIG.COURSE_DATES,
      "Where": WHERE,
      "Name": name,
      "Email": email,
      "Phone": phone,
      "Town/city": city,
      "Attendance": attendance,
      "Overnight stay": overnight,
      "Payment choice": waitlist ? "None yet (waiting list)" : payment,
      "e-Transfer expected": waitlist ? "None yet" : (due ? due.now + (due.later ? " now, " + due.later + " at arrival" : " in full") : "Amount to be confirmed for this tier"),
      "e-Transfer reference": name + " EHF Level 1",
      "Questions": questions || "None"
    };
    var payload = { _subject: "EHF Level 1 " + (waitlist ? "waiting list: " : "registration: ") + name, _template: "table", _captcha: "false" };
    Object.keys(fields).forEach(function (key) { payload[key] = fields[key]; });
    payload._replyto = email;
    return {
      payload: payload,
      name: name,
      waitlist: waitlist,
      due: due,
      payment: payment,
      input: { name: name, email: email, phone: phone, city: city, attendance: attendance, overnight: overnight, questions: questions },
      reference: name + " EHF Level 1",
      canonical: CANONICAL
    };
  }

  function confirmation(built) {
    // Returns { title, lines[] } for the confirmation panel.
    var to = CONFIG.ETRANSFER_TO;
    if (built.waitlist) {
      return {
        title: "You\u2019re on the waiting list.",
        lines: [
          "This course is full. We\u2019ve saved your place for the next course, " + CONFIG.NEXT_COURSE + ".",
          "No payment yet. We\u2019ll contact you."
        ]
      };
    }
    var lines = ["Send your e-Transfer to " + to + " to secure your spot."];
    if (built.due) {
      lines.push(built.due.later
        ? "Amount to send now: " + built.due.now + " (half, HST included). The other " + built.due.later + " is due at arrival."
        : "Amount to send: " + built.due.now + " (full price, HST included).");
    } else {
      lines.push("We\u2019ll email you the amount to send for your price level.");
    }
    lines.push("Reference: " + built.reference);
    lines.push(CONFIG.REFUND_LINE);
    return { title: "You\u2019re registered.", lines: lines };
  }


  function amountText(built) {
    if (!built.due) return "To be confirmed";
    return built.due.later ? built.due.now + " now, " + built.due.later + " at arrival" : built.due.now;
  }

  // Used only if the form service does not answer. Builds a ready-to-send email.
  function fallback(built) {
    var i = built.input;
    var kind = built.waitlist ? "waiting list" : "registration";
    var lines = [
      "Name: " + i.name,
      "Email: " + i.email,
      "Phone: " + i.phone,
      "Town/city: " + i.city,
      "Price level: " + i.attendance,
      "Overnight stay: " + i.overnight
    ];
    if (!built.waitlist) {
      lines.push("Payment choice: " + built.payment);
      lines.push("Amount: " + amountText(built));
    }
    if (i.questions) lines.push("Questions: " + i.questions);
    var subject = "EHF Level 1 " + kind;
    var href = "mailto:" + CONFIG.ETRANSFER_TO + "?subject=" + encodeURIComponent(subject) +
      "&body=" + encodeURIComponent(lines.join("\n"));

    var steps = [];
    if (built.waitlist) {
      steps.push("No payment yet. We\u2019ll contact you about the next course, " + CONFIG.NEXT_COURSE + ".");
    } else {
      steps.push("Send your e-Transfer to " + CONFIG.ETRANSFER_TO + " to secure your spot.");
      steps.push(built.due
        ? "Amount to send" + (built.due.later ? " now: " + built.due.now + ". The other " + built.due.later + " is due at arrival." : ": " + built.due.now + ".")
        : "We\u2019ll email you the amount for your price level.");
      steps.push("Reference: " + built.reference);
      steps.push(CONFIG.REFUND_LINE);
    }
    return {
      lead: "Our form is busy. Tap below to send your " + kind + " by email.",
      button: "Send my " + kind + " by email",
      href: href,
      subject: subject,
      body: lines.join("\n"),
      steps: steps
    };
  }

  function showError(message) {
    var slot = document.getElementById("form-error");
    slot.hidden = false;
    slot.textContent = message;
  }

  function applyMode() {
    var waitlist = isWaitlist();
    var pay = document.getElementById("pay-fieldset");
    var submit = document.getElementById("submit-btn");
    var intro = document.getElementById("register-intro");
    var radios = document.querySelectorAll("#reg input[name=payment]");
    document.getElementById("pay-full-amt").textContent = CONFIG.PAY_FULL_AMOUNT;
    document.getElementById("pay-half-amt").textContent = CONFIG.PAY_HALF_AMOUNT;
    document.getElementById("pay-half-bal").textContent = CONFIG.PAY_HALF_BALANCE;
    document.getElementById("refund-line").textContent = CONFIG.REFUND_LINE;
    Array.prototype.forEach.call(document.querySelectorAll(".etransfer-to"), function (el) {
      el.textContent = CONFIG.ETRANSFER_TO;
    });
    if (waitlist) {
      pay.hidden = true;
      Array.prototype.forEach.call(radios, function (r) { r.required = false; r.checked = false; });
      submit.textContent = "Join the waiting list";
      intro.textContent = "This course is full. Join the waiting list for the next course, " + CONFIG.NEXT_COURSE + ". No payment yet. We\u2019ll contact you.";
      document.getElementById("pay-note").hidden = true;
    } else {
      submit.textContent = "Register";
      intro.textContent = "Fill in the form to register. You\u2019ll then see how to send your e-Transfer to secure your spot.";
    }
  }


  function showFallback(built) {
    var f = fallback(built);
    document.getElementById("form-error").hidden = true;
    document.getElementById("fallback-lead").textContent = f.lead;
    var link = document.getElementById("fallback-mail");
    link.href = f.href;
    link.textContent = f.button;
    var box = document.getElementById("fallback-steps");
    box.textContent = "";
    f.steps.forEach(function (line) {
      var p = document.createElement("p");
      p.textContent = line;
      box.appendChild(p);
    });
    var panel = document.getElementById("fallback");
    panel.hidden = false;
    document.getElementById("fallback-lead").focus();
  }

  function wire(form) {
    var confirmPanel = document.getElementById("confirm");
    var submit = document.getElementById("submit-btn");
    applyMode();

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var built = buildRegistration(Object.fromEntries(new FormData(form).entries()));
      if (built.error) {
        showError(built.error);
        return;
      }
      if (form.querySelector("[name=_honey]").value) return;
      document.getElementById("form-error").hidden = true;
      document.getElementById("fallback").hidden = true;
      var label = submit.textContent;
      submit.disabled = true;
      submit.textContent = "Sending\u2026";

      var controller = typeof AbortController !== "undefined" ? new AbortController() : null;
      var timer = controller ? setTimeout(function () { controller.abort(); }, 12000) : null;
      fetch(ENDPOINT, {
        signal: controller ? controller.signal : undefined,
        method: "POST",
        headers: { "Content-Type": "application/json", "Accept": "application/json" },
        body: JSON.stringify(built.payload)
      }).then(function (res) {
        return res.json().catch(function () { return {}; }).then(function (data) {
          return { ok: res.ok, data: data };
        });
      }).then(function (result) {
        var success = result.ok && (result.data.success === true || result.data.success === "true");
        if (!success) throw new Error("not delivered");
        var c = confirmation(built);
        document.getElementById("confirm-title").textContent = c.title;
        var box = document.getElementById("confirm-lines");
        box.textContent = "";
        c.lines.forEach(function (line) {
          var p = document.createElement("p");
          p.textContent = line;
          box.appendChild(p);
        });
        form.hidden = true;
        document.getElementById("register-intro").hidden = true;
        document.getElementById("pay-note").hidden = true;
        confirmPanel.hidden = false;
        document.getElementById("confirm-title").focus();
      }).catch(function () {
        showFallback(built);
      }).then(function () {
        if (timer) clearTimeout(timer);
        submit.disabled = false;
        submit.textContent = label;
      });
    });
  }

  root.EhfLevel1 = {
    CONFIG: CONFIG,
    CANONICAL: CANONICAL,
    ENDPOINT: ENDPOINT,
    ATTENDANCE: ATTENDANCE,
    OVERNIGHT: OVERNIGHT,
    PAYMENT: PAYMENT,
    buildRegistration: buildRegistration,
    fallback: fallback,
    confirmation: confirmation
  };

  if (typeof document !== "undefined" && document.getElementById) {
    var form = document.getElementById("reg");
    if (form) wire(form);
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
