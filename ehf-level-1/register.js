(function (root) {
  "use strict";

  /* ---- Settings Carl can change. Edit only this block. ---- */
  var CONFIG = {
    SEATS_MAX: 12,
    SEATS_TAKEN: 0,                                  // set to 12 to switch the page to the waiting list
    NEXT_COURSE: "about one month later, date to be confirmed",
    ETRANSFER_TO: "quanyin144@gmail.com",
    // Paste the Apps Script web app URL here (ends in /exec). See ehf-level-1-backend/SETUP.md.
    // While this is empty, registrations go to FormSubmit only and no confirmation email is sent.
    APPS_SCRIPT_URL: "",
    COURSE_DATES: "January 16\u201317, 2027",
    PAY_FULL_AMOUNT: "$501.72",                      // $444 + HST
    PAY_HALF_AMOUNT: "$250.86",                      // $222 + HST, due now
    PAY_HALF_BALANCE: "$250.86",                     // due at arrival
    REFUND_LINE: "No refunds, but if you can\u2019t make it, your spot carries over to the next course."
  };
  /* ---- End of settings. ---- */

  var CANONICAL = "https://caroo-surrender.github.io/ai-for-beginners/ehf-level-1/";
  var ENDPOINT = "https://formsubmit.co/ajax/" + CONFIG.ETRANSFER_TO;
  var SCRIPT_TIMEOUT_MS = 25000;
  var FORMSUBMIT_TIMEOUT_MS = 12000;
  var WHERE = "The Light House, 15606 The Gore Rd, Caledon East, ON L7C 3E5";
  var FIRST_TIME = "First time ($444)";
  var DONATION = "5th+ (by donation)";
  var ATTENDANCE = [
    FIRST_TIME,
    "2nd ($222, 50% off)",
    "3rd ($111)",
    "4th ($55)",
    DONATION
  ];
  var OVERNIGHT = ["No", "1 night", "2 nights"];
  var PAY_FULL = "Pay in full";
  var PAY_HALF = "Half now, half at arrival";
  var PAY_DOOR = "Pay full amount at the door";
  var PAY_DONATION = "By donation";
  var PAYMENT = [PAY_FULL, PAY_HALF, PAY_DOOR];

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

  function newId() {
    return Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
  }

  function expectedText(built) {
    if (built.waitlist) return "None yet";
    if (built.donation) return "By donation";
    if (built.payment === PAY_DOOR) {
      return built.due
        ? "Nothing online, " + built.due.now + " at the door"
        : "Nothing online, full amount at the door (amount to be confirmed for this tier)";
    }
    if (built.due) return built.due.now + (built.due.later ? " now, " + built.due.later + " at arrival" : " in full");
    return "Amount to be confirmed for this tier";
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
    var dish = clean(input.dish, 80);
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
    var donation = attendance === DONATION;
    if (donation) payment = PAY_DONATION;
    if (!waitlist && !donation && PAYMENT.indexOf(payment) === -1) {
      return { error: "Choose how you would like to pay." };
    }

    var due = waitlist || donation ? null : amountDue(attendance, payment);
    var kind = waitlist ? "WAITING LIST (next course)" : "REGISTRATION";
    var built = {
      name: name,
      waitlist: waitlist,
      donation: donation && !waitlist,
      due: due,
      payment: payment,
      input: { name: name, email: email, phone: phone, city: city, attendance: attendance, overnight: overnight, dish: dish, questions: questions },
      reference: name + " EHF Level 1",
      canonical: CANONICAL
    };
    var expected = expectedText(built);
    var paymentLabel = waitlist ? "None yet (waiting list)" : payment;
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
      "Payment choice": paymentLabel,
      "e-Transfer expected": expected,
      "e-Transfer reference": built.reference,
      "Dish": dish || "None given",
      "Questions": questions || "None"
    };
    var id = newId();
    var payload = { _subject: "EHF Level 1 " + (waitlist ? "waiting list: " : "registration: ") + name, _template: "table", _captcha: "false" };
    Object.keys(fields).forEach(function (key) { payload[key] = fields[key]; });
    payload["Submission ID"] = id;
    payload._replyto = email;
    built.payload = payload;
    built.record = {
      id: id,
      waitlist: waitlist,
      name: name,
      email: email,
      phone: phone,
      city: city,
      attendance: attendance,
      overnight: overnight,
      payment: paymentLabel,
      expected: expected,
      reference: built.reference,
      dish: dish,
      questions: questions
    };
    return built;
  }

  function confirmation(built, result) {
    // Returns { title, lines[] } for the confirmation panel.
    var to = CONFIG.ETRANSFER_TO;
    var lines;
    if (built.waitlist) {
      return {
        title: "You\u2019re on the waiting list.",
        lines: [
          "This course is full. We\u2019ve saved your place for the next course, " + CONFIG.NEXT_COURSE + ".",
          "No payment yet. We\u2019ll contact you."
        ]
      };
    }
    if (built.donation) {
      lines = ["Your price level is by donation. Nothing to send now."];
    } else if (built.payment === PAY_DOOR) {
      lines = ["Nothing to pay online."];
      lines.push(built.due
        ? "Please bring the full amount, " + built.due.now + " (HST included), to pay at the door."
        : "Please bring the full amount to pay at the door. We\u2019ll email you the amount for your price level.");
      lines.push(CONFIG.REFUND_LINE);
    } else {
      lines = ["Send your e-Transfer to " + to + " to secure your spot."];
      if (built.due) {
        lines.push(built.due.later
          ? "Amount to send now: " + built.due.now + " (half, HST included). The other " + built.due.later + " is due at arrival."
          : "Amount to send: " + built.due.now + " (full price, HST included).");
      } else {
        lines.push("We\u2019ll email you the amount to send for your price level.");
      }
      lines.push("Reference: " + built.reference);
      lines.push(CONFIG.REFUND_LINE);
    }
    if (result && result.confirmationSent) lines.push("We\u2019ve emailed you a confirmation.");
    return { title: "You\u2019re registered.", lines: lines };
  }

  function amountText(built) {
    if (built.donation) return "By donation";
    if (built.payment === PAY_DOOR) {
      return built.due ? built.due.now + " at the door, nothing paid online" : "Full amount at the door, to be confirmed";
    }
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
      lines.push("Dish: " + (i.dish || "None given"));
    }
    if (i.questions) lines.push("Questions: " + i.questions);
    var subject = "EHF Level 1 " + kind;
    var href = "mailto:" + CONFIG.ETRANSFER_TO + "?subject=" + encodeURIComponent(subject) +
      "&body=" + encodeURIComponent(lines.join("\n"));

    var steps = [];
    if (built.waitlist) {
      steps.push("No payment yet. We\u2019ll contact you about the next course, " + CONFIG.NEXT_COURSE + ".");
    } else if (built.donation) {
      steps.push("Your price level is by donation. Nothing to send now.");
    } else if (built.payment === PAY_DOOR) {
      steps.push(built.due
        ? "Nothing to pay online. Please bring the full amount, " + built.due.now + ", to pay at the door."
        : "Nothing to pay online. Please bring the full amount to pay at the door. We\u2019ll email you the amount for your price level.");
      steps.push(CONFIG.REFUND_LINE);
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

  function postJson(fetchImpl, url, headers, body, timeoutMs) {
    var controller = typeof AbortController !== "undefined" ? new AbortController() : null;
    var timer = controller ? setTimeout(function () { controller.abort(); }, timeoutMs) : null;
    function done() { if (timer) clearTimeout(timer); }
    return fetchImpl(url, {
      signal: controller ? controller.signal : undefined,
      method: "POST",
      headers: headers,
      body: body
    }).then(function (res) {
      return res.json().catch(function () { return {}; }).then(function (data) {
        return { ok: res.ok, data: data || {} };
      });
    }).then(function (result) { done(); return result; }, function (err) { done(); throw err; });
  }

  function sendToScript(built, fetchImpl) {
    // text/plain keeps this a simple request, so the browser sends no preflight (Apps Script cannot answer one).
    return postJson(fetchImpl, CONFIG.APPS_SCRIPT_URL, { "Content-Type": "text/plain;charset=utf-8" },
      JSON.stringify(built.record), SCRIPT_TIMEOUT_MS).then(function (result) {
      if (!result.ok || result.data.ok !== true) throw new Error("script did not accept");
      return { via: "script", confirmationSent: result.data.confirmationSent === true };
    });
  }

  function sendToFormSubmit(built, fetchImpl) {
    return postJson(fetchImpl, ENDPOINT, { "Content-Type": "application/json", "Accept": "application/json" },
      JSON.stringify(built.payload), FORMSUBMIT_TIMEOUT_MS).then(function (result) {
      var success = result.ok && (result.data.success === true || result.data.success === "true");
      if (!success) throw new Error("not delivered");
      return { via: "formsubmit", confirmationSent: false };
    });
  }

  // Apps Script first (saves a row, emails Carl, emails the registrant). FormSubmit is the backup path.
  function send(built, fetchImpl) {
    fetchImpl = fetchImpl || (typeof fetch !== "undefined" ? fetch : null);
    if (!fetchImpl) return Promise.reject(new Error("no fetch"));
    if (!CONFIG.APPS_SCRIPT_URL) return sendToFormSubmit(built, fetchImpl);
    return sendToScript(built, fetchImpl).catch(function () { return sendToFormSubmit(built, fetchImpl); });
  }

  function showError(message) {
    var slot = document.getElementById("form-error");
    slot.hidden = false;
    slot.textContent = message;
  }

  function selectedAttendance() {
    var checked = document.querySelector("#reg input[name=attendance]:checked");
    return checked ? checked.value : "";
  }

  // Shows or hides the payment choices and the dish field for the current price level and mode.
  function updatePayment() {
    var waitlist = isWaitlist();
    var donation = selectedAttendance() === DONATION;
    var pay = document.getElementById("pay-fieldset");
    var radios = document.querySelectorAll("#reg input[name=payment]");
    var hidePay = waitlist || donation;
    pay.hidden = hidePay;
    Array.prototype.forEach.call(radios, function (r, index) {
      if (hidePay) r.checked = false;
      r.required = !hidePay && index === 0;
    });
    document.getElementById("dish-block").hidden = waitlist;
    if (waitlist) document.getElementById("dish").value = "";
  }

  function applyMode() {
    var waitlist = isWaitlist();
    var submit = document.getElementById("submit-btn");
    var intro = document.getElementById("register-intro");
    document.getElementById("pay-full-amt").textContent = CONFIG.PAY_FULL_AMOUNT;
    document.getElementById("pay-half-amt").textContent = CONFIG.PAY_HALF_AMOUNT;
    document.getElementById("pay-half-bal").textContent = CONFIG.PAY_HALF_BALANCE;
    document.getElementById("pay-door-amt").textContent = CONFIG.PAY_FULL_AMOUNT;
    document.getElementById("refund-line").textContent = CONFIG.REFUND_LINE;
    Array.prototype.forEach.call(document.querySelectorAll(".etransfer-to"), function (el) {
      el.textContent = CONFIG.ETRANSFER_TO;
    });
    updatePayment();
    if (waitlist) {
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
    Array.prototype.forEach.call(form.querySelectorAll("input[name=attendance]"), function (r) {
      r.addEventListener("change", updatePayment);
    });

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

      send(built).then(function (result) {
        var c = confirmation(built, result);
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
    confirmation: confirmation,
    send: send
  };

  if (typeof document !== "undefined" && document.getElementById) {
    var form = document.getElementById("reg");
    if (form) wire(form);
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
