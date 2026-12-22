/**
 * EHF Level 1 registration receiver.
 *
 * Bound to a Google Sheet in the quanyin144@gmail.com account and deployed as a web app
 * (Execute as: Me, Who has access: Anyone). For each registration it:
 *   1. adds a row to the "Registrations" sheet (the permanent record),
 *   2. emails every detail to the EHF inbox,
 *   3. emails the registrant a confirmation, sent from this account.
 *
 * Setup steps: see SETUP.md next to this file.
 */

var EHF = {
  SHEET_NAME: "Registrations",
  OWNER_EMAIL: "quanyin144@gmail.com",
  SENDER_NAME: "EHF Holistic Services Canada",
  CONFIRM_SUBJECT: "You're registered for EHF Level 1",
  CONFIRM_COOLDOWN_SECONDS: 600,
  MIN_MAIL_QUOTA: 4,
  HEADERS: [
    "Received", "Submission ID", "Type", "Name", "Email", "Phone", "Town/city",
    "Price level", "Overnight stay", "Payment choice", "e-Transfer expected",
    "e-Transfer reference", "Dish", "Questions", "Notification email", "Confirmation email"
  ]
};

function doGet() {
  return json_({ ok: true, service: "EHF Level 1 registration" });
}

function doPost(e) {
  var data;
  try {
    data = JSON.parse((e && e.postData && e.postData.contents) || "{}");
  } catch (err) {
    return json_({ ok: false, error: "bad_request" });
  }
  var lock = LockService.getScriptLock();
  try {
    lock.waitLock(20000);
  } catch (err) {
    return json_({ ok: false, error: "busy" });
  }
  try {
    return json_(handleRegistration_(data, realServices_()));
  } catch (err) {
    return json_({ ok: false, error: "server_error" });
  } finally {
    lock.releaseLock();
  }
}

/** Run this once from the editor to grant permissions (Sheets and Gmail sending). */
function authorizeOnce() {
  SpreadsheetApp.getActiveSpreadsheet().getName();
  Logger.log("Mail quota left today: " + MailApp.getRemainingDailyQuota());
}

/** Optional: run from the editor to send yourself a sample confirmation email. */
function sendSampleConfirmation() {
  var sample = cleanRecord_({
    id: "sample", name: "Sample Guest", email: EHF.OWNER_EMAIL, phone: "(905) 555-0100",
    city: "Caledon East", attendance: "First time ($444)", overnight: "1 night",
    payment: "Pay in full", expected: "$501.72 in full", reference: "Sample Guest EHF Level 1",
    dish: "Salad", questions: "Is there parking?"
  });
  MailApp.sendEmail({
    to: EHF.OWNER_EMAIL,
    subject: EHF.CONFIRM_SUBJECT,
    body: confirmationBody_(sample),
    name: EHF.SENDER_NAME,
    replyTo: EHF.OWNER_EMAIL
  });
}

function realServices_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName(EHF.SHEET_NAME) || ss.insertSheet(EHF.SHEET_NAME);
  return {
    sheet: sheet,
    mail: MailApp,
    cache: CacheService.getScriptCache(),
    now: function () { return new Date(); },
    format: function (date) {
      return Utilities.formatDate(date, Session.getScriptTimeZone(), "EEE MMM d, yyyy, h:mm a");
    }
  };
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function oneLine_(value, max) {
  var text = String(value == null ? "" : value).replace(/\s+/g, " ").trim();
  return text.length > max ? text.slice(0, max).trim() : text;
}

function cleanRecord_(raw) {
  return {
    id: oneLine_(raw.id, 40),
    waitlist: raw.waitlist === true,
    name: oneLine_(raw.name, 60),
    email: oneLine_(raw.email, 80),
    phone: oneLine_(raw.phone, 32),
    city: oneLine_(raw.city, 48),
    attendance: oneLine_(raw.attendance, 40),
    overnight: oneLine_(raw.overnight, 12),
    payment: oneLine_(raw.payment, 40),
    expected: oneLine_(raw.expected, 120),
    reference: oneLine_(raw.reference, 80),
    dish: oneLine_(raw.dish, 80),
    questions: oneLine_(raw.questions, 200)
  };
}

function validate_(r) {
  if (!r.id) return "missing_id";
  if (!r.name) return "missing_name";
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(r.email)) return "bad_email";
  if (r.phone.replace(/\D/g, "").length < 7) return "bad_phone";
  if (r.city.length < 2) return "bad_city";
  if (!r.attendance || !r.overnight) return "missing_choice";
  return "";
}

function notificationBody_(r, whenText) {
  return [
    r.waitlist ? "New EHF Level 1 WAITING LIST entry." : "New EHF Level 1 registration.",
    "",
    "Name: " + r.name,
    "Email: " + r.email,
    "Phone: " + r.phone,
    "Town/city: " + r.city,
    "Price level: " + r.attendance,
    "Overnight stay: " + r.overnight,
    "Payment choice: " + r.payment,
    "e-Transfer expected: " + r.expected,
    "e-Transfer reference: " + r.reference,
    "Dish: " + (r.dish || "None given"),
    "Questions: " + (r.questions || "None"),
    "",
    "Received: " + whenText,
    "Submission ID: " + r.id,
    "Reply to this email to write to the registrant."
  ].join("\n");
}

function confirmationBody_(r) {
  return [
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
    "Name: " + r.name,
    "Price level: " + r.attendance,
    "Payment: " + r.payment,
    "Overnight stay: " + r.overnight,
    "Dish: " + (r.dish || "None given"),
    "Questions: " + (r.questions || "None"),
    "",
    "See you there,",
    "Carl",
    "EHF Holistic Services Canada"
  ].join("\n");
}

/**
 * Core logic with injected services so it can be tested without Google.
 * services = { sheet, mail, cache, now, format }
 * The row is saved first, so a mail problem never loses a registration.
 */
function handleRegistration_(raw, services) {
  var r = cleanRecord_(raw || {});
  var problem = validate_(r);
  if (problem) return { ok: false, error: problem };

  var sheet = services.sheet;
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(EHF.HEADERS);
    sheet.setFrozenRows(1);
  }
  var lastRow = sheet.getLastRow();
  if (lastRow > 1) {
    var ids = sheet.getRange(2, 2, lastRow - 1, 1).getValues();
    for (var i = 0; i < ids.length; i++) {
      if (String(ids[i][0]) === r.id) return { ok: true, duplicate: true, confirmationSent: false };
    }
  }

  var when = services.now();
  sheet.appendRow([
    when, r.id, r.waitlist ? "Waiting list" : "Registration", r.name, r.email, r.phone, r.city,
    r.attendance, r.overnight, r.payment, r.expected, r.reference, r.dish, r.questions, "Pending", "Pending"
  ]);
  var row = sheet.getLastRow();
  var mail = services.mail;

  var notified = "Skipped (daily mail limit)";
  var confirmed = "Skipped (daily mail limit)";
  var confirmationSent = false;

  if (mail.getRemainingDailyQuota() >= EHF.MIN_MAIL_QUOTA) {
    try {
      mail.sendEmail({
        to: EHF.OWNER_EMAIL,
        subject: "EHF Level 1 " + (r.waitlist ? "waiting list: " : "registration: ") + r.name,
        body: notificationBody_(r, services.format(when)),
        name: EHF.SENDER_NAME,
        replyTo: r.email
      });
      notified = "Sent";
    } catch (err) {
      notified = "Failed";
    }

    var cooldownKey = "confirm:" + r.email.toLowerCase();
    if (r.waitlist) {
      confirmed = "Not needed (waiting list)";
    } else if (services.cache.get(cooldownKey)) {
      confirmed = "Skipped (repeat within 10 minutes)";
    } else {
      try {
        mail.sendEmail({
          to: r.email,
          subject: EHF.CONFIRM_SUBJECT,
          body: confirmationBody_(r),
          name: EHF.SENDER_NAME,
          replyTo: EHF.OWNER_EMAIL
        });
        services.cache.put(cooldownKey, "1", EHF.CONFIRM_COOLDOWN_SECONDS);
        confirmed = "Sent";
        confirmationSent = true;
      } catch (err) {
        confirmed = "Failed";
      }
    }
  }

  sheet.getRange(row, EHF.HEADERS.length - 1, 1, 2).setValues([[notified, confirmed]]);
  return { ok: true, confirmationSent: confirmationSent };
}
