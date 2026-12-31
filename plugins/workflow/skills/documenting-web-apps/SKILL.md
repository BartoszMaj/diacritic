---
name: documenting-web-apps
description: Create or update a user manual for a web application by signing in as each role, walking through every flow in a browser, and writing down what really happens, with screenshots. Produces one HTML file that people can read or print to PDF and that agents can search by section. Use whenever the user asks for a user manual, user guide, help document, or end-user documentation for an app, wants a guide for new users or a support team, or wants an existing manual brought up to date. Not for developer documentation such as a README or an API reference.
---

# Document a web app

Write the manual from what you see in the running app. The code tells you which pages exist. Only the app tells you what a user meets there.

The result is one HTML file and a folder of screenshots. People read it in a browser or print it. Agents use the same file, because every section has a stable anchor.

## 1. Agree on the basics

Ask only for what you cannot find out:

- The address of the app. Use a local or test environment, because you will create, change, and delete things. If only production is available, stop at every step that changes data, and agree with the user on what you may do. Also ask whether the environment sends real emails or charges real cards, and where you can read the emails it sends.
- The address that real users will open, and how they get an account, if the app does not show it.
- One test account for each role. If the user prefers, they sign in themselves in the browser and you continue from there.
- A support contact, and real questions from users for the FAQ, if they have any.

Do not ask for a list of pages. You find that yourself.

You need a tool that controls a browser and takes screenshots. If you have none, say so, and do not write the manual from the code alone.

Start the app if it is not running, and remember what you started, so that you can stop it at the end. Read the project's setup instructions first, and install what they list. A missing tool makes a feature fail that works for real users.

**If a manual already exists,** read section 5 before you go on. Save new screenshots to a scratch folder until you have done its checks.

## 2. Map the app

Read the routes, the navigation, and the permission rules in the code. List each role, its pages, and the flows on each page. The app's text files, such as `config/locales`, are a quick source of labels, dialogs, and messages. If you cannot find the routes, or have no access to the code, build the list from the app's own navigation, and say so in the report.

Keep the flows in a scratch file: one line for each flow, with the roles that have it and a status of to do, done, broken, or not done. Update it as you go. On a large app it is the only reliable record of what you performed.

Put the roles that most people have first. If you run out of time, the manual then covers the most readers. When several roles share a flow, plan to walk it fully once, as the most basic of those roles. For the other roles, check only what differs: menus, buttons, fields, and pages they may not open.

Show the user the list before you start. This is the cheapest moment to leave something out or add a flow you missed. If nobody can answer, go on, and repeat the list in the report.

## 3. Walk through every flow

For each role, sign in and do each flow on your list for real: click, type, and submit. This includes the small steps you mention in passing, such as an extra menu item or a button in a warning.

- **Check the result.** Look for the new record, the changed value, or the new address. A click that raised no error may still have done nothing.
- **Write down the words on the screen** exactly: buttons, labels, and messages.
- **Take a screenshot** where the reader needs to see something. One for each flow is usually enough, and a simple confirmation needs none. Take it before you trigger mistakes, so that it shows no error messages. Use a window just wide enough to show every column of a table. Capture the full page without a large footer, or only the visible window when a dialog is open. Leave out anything that exists only in development, such as a test sign-in link. Save it in `assets/`, named like the section it belongs to, plus the step: `admin-users-invite-form.png`.
- **Trigger the common mistakes:** submit a required field empty, enter an invalid value, or open a page the role may not see. Write down the real message and how you got past it. The Troubleshooting section comes only from this. In development mode, a refused page may show a debug page that real users never see. Do not describe that one.
- **Compare with the map.** Report a page that exists in the code and cannot be reached, and a flow that does not work.
- **If something visible is broken,** such as a button that does nothing, do not write steps for it. Add one sentence where the reader will see it: "**Mark as done** does not work yet." Tell the user, so that they can fix it or remove the sentence. First rule out your own setup, such as a missing tool or setting. If the setup is the cause, fix it and try again. If you cannot, list the flow as not done.
- **Follow a flow into the emails it sends.** Open them in the test inbox, and write down the subject, the sender's name, and the button to select.
- **If you cannot test the real sign-in,** for example because it goes through another organization, describe only the app's own pages, and say which service handles the rest. List it in the report. Do not describe a sign-in that exists only for testing.

Look at every screenshot before you use it. It must not show real personal data, passwords, tokens, or a page that is still loading.

If you could not do a flow, for example because an account is missing, list it in the report. Leave it out of a new manual. In an existing one, keep the old section.

## 4. Write the manual

Start from [references/manual-skeleton.html](references/manual-skeleton.html), and replace all of its text. Keep this order:

1. **Introduction:** what the app is for, and who the manual is for
2. **Contents,** with a link to every `h2` and `h3`
3. **Getting started:** how each role gets an account and signs in
4. **Guides:** an `h2` for each role and an `h3` for each flow, with numbered steps. If roles share a flow, write it once, under the most basic role that has it, and link to it from the others. With more than three roles, start Getting started with a table that helps readers find theirs
5. **Troubleshooting:** only messages you saw, and only those that do not already say what to do
6. **FAQ:** only questions the user gave you. If there are none, say "No questions yet."
7. **Support:** the contact the user gave you, or one that the app shows. If there is none, leave a placeholder.

Mark everything the user has to fill in or confirm with `<span class="todo">`, so that it stands out and can be found.

Rules:

- **Write only what you performed.** Before you finish, compare every step with your flow list. Try each step you have not done, or remove it.
- **Write for someone who has never seen the app.** One action for each step, in plain words, with the exact label in bold.
- **Give every `h2` and `h3` a stable `id`** in the form `<role>-<feature>[-<flow>]`, such as `admin-users-invite`. Sections that belong to no role start with their own name, such as `getting-started-sign-in` or `troubleshooting-empty-title`. Keep the existing ones when you update a manual, because people and agents link to them.
- **Never print a password** or another credential, even of a test account. Describe how a user gets access.
- **Describe each image** in its `alt` text.
- **Load nothing from the internet.** Styles are inline, and images are relative paths, so that the file works offline and prints the same everywhere.
- **Do not add a second version for agents,** such as a JSON file. Two versions drift apart.

Save it as `docs/user-manual/user-manual.html`, with the images in `docs/user-manual/assets/`, unless the project has its own place for documentation. Keep scripts and unused screenshots out of that folder.

## 5. Update an existing manual

Walk through the app again, and rebuild the whole file, so that nothing outdated stays. Before you replace anything:

1. Check that the old manual **and its screenshots** are committed. If they are not, ask the user before you overwrite them.
2. Read it. Keep the anchors, the FAQ, the support contact, and any text that a person clearly added by hand. If such text no longer matches the app, ask.
3. Keep the sections and screenshots of flows you could not repeat this time, and list them as not checked. Remove a section only if you saw that the feature is gone, or the user agrees.
4. After the rebuild, delete the screenshots that the manual no longer uses, and tell the user which sections changed.

## 6. Check it

```bash
python3 <skill>/scripts/check_manual.py docs/user-manual/user-manual.html
```

It reports broken links and anchors, headings without an `id`, duplicate ids, missing images, images without `alt` text, files that load from the internet, and screenshots that nothing uses. It also lists the placeholders that are left, and addresses of a local machine. Placeholders do not count as problems.

Then open the file in the browser, look at every section, and look at the print view or a PDF. If your browser tool refuses local files, serve the folder on a local port. Finally, follow one guide for each role exactly as written, as if you had never seen the app. Correct what you had to guess. Read the sign-in sections once more, and confirm that no password is in them.

Remove the test data you created, if the app allows it and the user has not asked to keep it. Tell the user what you could not remove. Stop the server if you started it, and delete files that your browser tool left behind.

## Report

Give the user the path to the manual, the roles and flows it covers, the flows you could not document or recheck and why, problems you noticed in the app, and any placeholder they still have to fill in.
