# EHF Level 1 registrations: one-time setup (about 10 minutes)

This makes every registration:

- save a row in a Google Sheet (your permanent list),
- email you every detail at quanyin144@gmail.com,
- email the registrant a confirmation, sent from quanyin144@gmail.com.

It is free and runs inside the quanyin144 Google account. Do all of this while signed in as **quanyin144@gmail.com**.

## Steps

1. Go to https://sheets.new. Name the sheet **EHF Level 1 registrations**.
2. In the sheet, choose **Extensions**, then **Apps Script**. A code editor opens.
3. Select everything in the editor and delete it.
4. Open `Code.gs` (in this folder, on GitHub) and press **Raw**. Select all, copy, and paste it into the editor. Click the disk icon (**Save**). If asked for a project name, use **EHF registrations**.
5. In the function drop-down at the top of the editor choose **authorizeOnce**, then click **Run**.
6. A window asks for permission. Click **Review permissions**, choose quanyin144@gmail.com, then **Advanced**, then **Go to EHF registrations (unsafe)**, then **Allow**. The "unsafe" wording is normal for your own script. It asks to use your Sheets and to send email as you.
7. Click **Deploy**, then **New deployment**. Click the gear next to "Select type" and choose **Web app**.
   - Description: `EHF registrations`
   - Execute as: **Me (quanyin144@gmail.com)**
   - Who has access: **Anyone**
8. Click **Deploy**. Copy the **Web app URL** (it ends in `/exec`).
9. Paste that URL into a new browser tab. You should see `{"ok":true,"service":"EHF Level 1 registration"}`. If you see a sign-in page instead, Who has access is not set to Anyone: go to **Deploy**, **Manage deployments**, the pencil, fix it, and choose **New version**.
10. Put the URL on the page. On GitHub open `ehf-level-1/register.js`, click the pencil, and paste the URL between the quotes in this line near the top, then commit:

    ```
    APPS_SCRIPT_URL: "",
    ```

    Or send the URL to whoever maintains the page and they will do it.

## Test it

1. Open the live page and register with an email address of your own (not a real student), for example a second email you own.
2. Within a minute you should see: a new row in the sheet (tab **Registrations**), a notification email in quanyin144@gmail.com, and the confirmation email in your test inbox.
3. Delete the test row from the sheet.

Optional: in the Apps Script editor run **sendSampleConfirmation** to email yourself a sample of the confirmation text without using the page.

## Good to know

- The page still falls back to FormSubmit if the script does not answer, and to the "Send my registration by email" link if both fail. FormSubmit only emails you; it cannot send the registrant a confirmation.
- Each registration is also a row in the sheet, so nothing is lost if an email goes to spam. Columns **Notification email** and **Confirmation email** show whether each email was sent.
- If you change `Code.gs` later, paste the new code, then **Deploy**, **Manage deployments**, the pencil, **Version: New version**, **Deploy**. The URL stays the same.
- Free Gmail can send about 100 emails a day through scripts. A full course is about 24, so this is plenty. If the limit is reached, the row is still saved.
- A second registration from the same email address within 10 minutes is saved but does not send another confirmation email.
- Waiting list entries are saved and emailed to you. They do not get the "You're registered" email.
