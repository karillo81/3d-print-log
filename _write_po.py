#!/usr/bin/env python3
# Writes the complete Czech messages.po file with all translations
import os

po = r"""# Czech translations for 3D Print Log.
# Copyright (C) 2026
#
msgid ""
msgstr ""
"Project-Id-Version: 3d-provozni-kniha\n"
"Report-Msgid-Bugs-To: \n"
"POT-Creation-Date: 2026-03-21 23:07+0100\n"
"PO-Revision-Date: 2026-03-21 23:07+0100\n"
"Last-Translator: \n"
"Language: cs\n"
"Language-Team: cs\n"
"Plural-Forms: nplurals=3; plural=((n==1) ? 0 : (n>=2 && n<=4) ? 1 : 2);\n"
"MIME-Version: 1.0\n"
"Content-Type: text/plain; charset=utf-8\n"
"Content-Transfer-Encoding: 8bit\n"
"Generated-By: Babel 2.18.0\n"

#: app.py - navigation
msgid "Orders"
msgstr "Zak\u00e1zky"

msgid "Prints"
msgstr "Tisky"

msgid "Printers"
msgstr "Tisk\u00e1rny"

msgid "Users"
msgstr "U\u017eivatel\u00e9"

msgid "API Key"
msgstr "API kl\u00ed\u010d"

msgid "SMTP"
msgstr "SMTP"

msgid "Logout (%(u)s)"
msgstr "Odhl\u00e1sit (%(u)s)"

#: login / setup
msgid "Print Log"
msgstr "Provozn\u00ed kniha"

msgid "First-time setup \u2014 create admin account"
msgstr "Prvn\u00ed spu\u0161t\u011bn\u00ed \u2014 vytvo\u0159te spr\u00e1vcovsk\u00fd \u00fa\u010det"

msgid "Username"
msgstr "U\u017eivatelsk\u00e9 jm\u00e9no"

msgid "Password"
msgstr "Heslo"

msgid "Confirm password"
msgstr "Potvrdit heslo"

msgid "Admin username"
msgstr "Jm\u00e9no spr\u00e1vce"

msgid "Email"
msgstr "E-mail"

msgid "Log in"
msgstr "P\u0159ihl\u00e1sit se"

msgid "Create admin account"
msgstr "Vytvo\u0159it spr\u00e1vcovsk\u00fd \u00fa\u010det"

#: common actions
msgid "Save changes"
msgstr "Ulo\u017eit zm\u011bny"

msgid "Cancel"
msgstr "Zru\u0161it"

msgid "Edit"
msgstr "Upravit"

msgid "Delete"
msgstr "Smazat"

msgid "View"
msgstr "Zobrazit"

msgid "Assign"
msgstr "P\u0159i\u0159adit"

msgid "Check"
msgstr "Zkontrolovat"

msgid "Notes"
msgstr "Pozn\u00e1mky"

msgid "Status"
msgstr "Stav"

msgid "Actions"
msgstr "Akce"

msgid "Active"
msgstr "Aktivn\u00ed"

msgid "yes"
msgstr "ano"

msgid "no"
msgstr "ne"

#: statuses
msgid "in progress"
msgstr "prob\u00edh\u00e1"

msgid "done"
msgstr "hotovo"

msgid "failed"
msgstr "selhalo"

msgid "cancelled"
msgstr "zru\u0161eno"

msgid "open"
msgstr "otev\u0159eno"

msgid "In Progress"
msgstr "Prob\u00edh\u00e1"

msgid "Done"
msgstr "Hotovo"

msgid "Failed"
msgstr "Selhalo"

msgid "Cancelled"
msgstr "Zru\u0161eno"

#: orders (index + order_form + order_detail)
msgid "Total orders"
msgstr "Celkem zak\u00e1zek"

msgid "Prints done"
msgstr "Tisky hotov\u00e9"

msgid "In progress"
msgstr "Prob\u00edh\u00e1j\u00edc\u00ed"

msgid "Material used"
msgstr "Spot\u0159eba materi\u00e1lu"

msgid "Unassigned prints"
msgstr "Nep\u0159i\u0159azen\u00e9 tisky"

msgid "+ New Order"
msgstr "+ Nov\u00e1 zak\u00e1zka"

msgid "Assign %(n)s print"
msgstr "P\u0159i\u0159adit %(n)s tisk"

msgid "Assign %(n)s prints"
msgstr "P\u0159i\u0159adit %(n)s tisk\u016f"

msgid "Order ID"
msgstr "\u010c\u00edslo zak\u00e1zky"

msgid "Order Name"
msgstr "N\u00e1zev zak\u00e1zky"

msgid "Parts"
msgstr "D\u00edly"

msgid "Created"
msgstr "Vytvo\u0159eno"

msgid "New Order"
msgstr "Nov\u00e1 zak\u00e1zka"

msgid "Edit Order"
msgstr "Upravit zak\u00e1zku"

msgid "Create order"
msgstr "Vytvo\u0159it zak\u00e1zku"

msgid "e.g. ZAK-2026-042"
msgstr "nap\u0159. ZAK-2026-042"

msgid "e.g. Brackets for customer X"
msgstr "nap\u0159. Konzoly pro z\u00e1kazn\u00edka X"

msgid "Customer details, deadline, etc."
msgstr "Informace o z\u00e1kazn\u00edkovi, term\u00edn apod."

msgid "+ Add Part"
msgstr "+ P\u0159idat d\u00edl"

msgid "Delete order %(id)s? Parts will be deleted, prints will become unassigned."
msgstr "Smazat zak\u00e1zku %(id)s? D\u00edly budou odstran\u011bny, tisky budou nep\u0159i\u0159azeny."

msgid "No orders yet. Hit + New Order to create one."
msgstr "Zat\u00edm \u017e\u00e1dn\u00e9 zak\u00e1zky. Klikn\u011bte na + Nov\u00e1 zak\u00e1zka."

msgid "No parts in this order yet. Hit + Add Part to add one."
msgstr "Zat\u00edm \u017e\u00e1dn\u00e9 d\u00edly. Klikn\u011bte na + P\u0159idat d\u00edl."

msgid "No prints linked to this part yet."
msgstr "K tomuto d\u00edlu zat\u00edm nejsou p\u0159i\u0159azeny \u017e\u00e1dn\u00e9 tisky."

msgid "File"
msgstr "Soubor"

msgid "Started"
msgstr "Spu\u0161t\u011bno"

msgid "Duration"
msgstr "Doba"

msgid "Grams"
msgstr "Gramy"

#: parts (part_form)
msgid "New Part"
msgstr "Nov\u00fd d\u00edl"

msgid "Edit Part"
msgstr "Upravit d\u00edl"

msgid "Add Part to %(order)s"
msgstr "P\u0159idat d\u00edl k zak\u00e1zce %(order)s"

msgid "Part name"
msgstr "N\u00e1zev d\u00edlu"

msgid "Quantity needed"
msgstr "Po\u017eadovan\u00e9 mno\u017estv\u00ed"

msgid "e.g. Left bracket"
msgstr "nap\u0159. Lev\u00e9 ucho"

msgid "Material requirements, orientation, etc."
msgstr "Po\u017eadavky na materi\u00e1l, orientace apod."

msgid "Add part"
msgstr "P\u0159idat d\u00edl"

#: prints (prints + form + unassigned + assign)
msgid "All Prints"
msgstr "V\u0161echny tisky"

msgid "+ New Print"
msgstr "+ Nov\u00fd tisk"

msgid "Model"
msgstr "Model"

msgid "Order"
msgstr "Zak\u00e1zka"

msgid "Part"
msgstr "D\u00edl"

msgid "Printer"
msgstr "Tisk\u00e1rna"

msgid "Material"
msgstr "Materi\u00e1l"

msgid "Est. Time"
msgstr "Odh. \u010das"

msgid "Record New Print"
msgstr "Zaznamenat nov\u00fd tisk"

msgid "Edit Print #%(id)s"
msgstr "Upravit tisk \u010d. %(id)s"

msgid "Model / File name"
msgstr "Model / N\u00e1zev souboru"

msgid "Estimated grams"
msgstr "Odhadovan\u00e9 gramy"

msgid "Assign to part"
msgstr "P\u0159i\u0159adit k d\u00edlu"

msgid "Started at"
msgstr "Spu\u0161t\u011bno dne"

msgid "Finished at"
msgstr "Dokon\u010deno dne"

msgid "Est. duration"
msgstr "Odh. doba tisku"

msgid "Print duration"
msgstr "Doba tisku"

msgid "Total duration"
msgstr "Celkov\u00e1 doba"

msgid "Layer adhesion issues, supports used, etc."
msgstr "Probl\u00e9my s adhez\u00ed, pou\u017eit\u00e9 podpory apod."

msgid "Start / Record print"
msgstr "Spustit / Zaznamenat tisk"

msgid "e.g. bracket_v3.gcode"
msgstr "nap\u0159. konzola_v3.gcode"

msgid "e.g. PLA, PETG, ABS"
msgstr "nap\u0159. PLA, PETG, ABS"

msgid "e.g. 85.5"
msgstr "nap\u0159. 85,5"

msgid "\u2014 none \u2014"
msgstr "\u2014 \u017e\u00e1dn\u00e1 \u2014"

msgid "\u2014 unassigned \u2014"
msgstr "\u2014 nep\u0159i\u0159azeno \u2014"

msgid "Unassigned Prints"
msgstr "Nep\u0159i\u0159azen\u00e9 tisky"

msgid "These prints are not linked to any order/part. Assign them to track progress."
msgstr "Tyto tisky nejsou p\u0159i\u0159azeny k \u017e\u00e1dn\u00e9 zak\u00e1zce/d\u00edlu. P\u0159i\u0159a\u010fte je pro sledov\u00e1n\u00ed pr\u016fb\u011bhu."

msgid "All prints are assigned. Nothing to do here."
msgstr "V\u0161echny tisky jsou p\u0159i\u0159azeny. Zde nen\u00ed co d\u011blat."

msgid "No prints recorded yet."
msgstr "Zat\u00edm \u017e\u00e1dn\u00e9 tisky."

msgid "Delete this record?"
msgstr "Smazat tento z\u00e1znam?"

msgid "Assign Print #%(id)s"
msgstr "P\u0159i\u0159adit tisk \u010d. %(id)s"

msgid "\u2014 select order \u2014"
msgstr "\u2014 vyberte zak\u00e1zku \u2014"

msgid "\u2014 select part \u2014"
msgstr "\u2014 vyberte d\u00edl \u2014"

#: printers
msgid "Add printer"
msgstr "P\u0159idat tisk\u00e1rnu"

msgid "Printer name"
msgstr "N\u00e1zev tisk\u00e1rny"

msgid "Moonraker URL"
msgstr "URL Moonrakeru"

msgid "Last seen"
msgstr "Naposledy vid\u011bna"

msgid "Delete printer %(name)s?"
msgstr "Smazat tisk\u00e1rnu %(name)s?"

msgid "Edit Printer"
msgstr "Upravit tisk\u00e1rnu"

msgid "\u2014 not configured \u2014"
msgstr "\u2014 nenakonfigur\u00f3v\u00e1no \u2014"

msgid "e.g. Mingda1000"
msgstr "nap\u0159. Mingda1000"

msgid "e.g. http://192.168.1.50:7125"
msgstr "nap\u0159. http://192.168.1.50:7125"

#: users
msgid "Add user"
msgstr "P\u0159idat u\u017eivatele"

msgid "Role"
msgstr "Role"

msgid "Admin privileges"
msgstr "Opr\u00e1vn\u011bn\u00ed spr\u00e1vce"

msgid "Create user"
msgstr "Vytvo\u0159it u\u017eivatele"

msgid "Admin"
msgstr "Spr\u00e1vce"

msgid "you"
msgstr "vy"

msgid "Delete user %(name)s?"
msgstr "Smazat u\u017eivatele %(name)s?"

msgid "Edit User"
msgstr "Upravit u\u017eivatele"

msgid "New password"
msgstr "Nov\u00e9 heslo"

msgid "Leave blank to keep current"
msgstr "Ponechte pr\u00e1zdn\u00e9 pro zachov\u00e1n\u00ed st\u00e1vaj\u00edc\u00edho"

msgid "e.g. operator, manager"
msgstr "nap\u0159. oper\u00e1tor, mana\u017eer"

#: smtp
msgid "SMTP / Email Settings"
msgstr "Nastaven\u00ed SMTP / e-mailu"

msgid "Emails are sent to every user whose role is audit and who has an email address set. Notifications are triggered automatically when a new print arrives via the webhook."
msgstr "E-maily jsou odes\u00edl\u00e1ny ka\u017ed\u00e9mu u\u017eivateli s rol\u00ed \u201eaudit\u201c, kter\u00fd m\u00e1 nastavenou e-mailovou adresu. Ozn\u00e1men\u00ed jsou spu\u0161t\u011bna automaticky p\u0159i p\u0159\u00edchodu nov\u00e9ho tisku p\u0159es webhook."

msgid "SMTP host"
msgstr "Server SMTP"

msgid "Port"
msgstr "Port"

msgid "Username / address"
msgstr "U\u017eivatel / adresa"

msgid "leave blank to keep current"
msgstr "ponechte pr\u00e1zdn\u00e9 pro zachov\u00e1n\u00ed st\u00e1vaj\u00edc\u00edho"

msgid "From address"
msgstr "Adresa odes\u00edlatele"

msgid "optional, defaults to username"
msgstr "voliteln\u00e9, v\u00fdchoz\u00ed je u\u017eivatelsk\u00e9 jm\u00e9no"

msgid "Use STARTTLS (recommended for port 587)"
msgstr "Pou\u017e\u00edt STARTTLS (doporu\u010deno pro port 587)"

msgid "Save settings"
msgstr "Ulo\u017eit nastaven\u00ed"

msgid "Send test email"
msgstr "Odeslat testovac\u00ed e-mail"

msgid "Sends a test message to your own account email"
msgstr "Ode\u0161le testovac\u00ed zpr\u00e1vu na v\u00e1\u0161 e-mail"

msgid "Save settings above before testing."
msgstr "Nejprve ulo\u017ete nastaven\u00ed v\u00fd\u0161e."

msgid "no email set on your account"
msgstr "e-mail nen\u00ed nastaven"

#: api key page
msgid "Webhook API Key"
msgstr "Webhook API kl\u00ed\u010d"

msgid "Use this key to authenticate Moonraker webhook requests. Pass it as X-Api-Key header or ?apikey= query parameter."
msgstr "Tento kl\u00ed\u010d slou\u017e\u00ed k ov\u011b\u0159ov\u00e1n\u00ed webhook po\u017eadavk\u016f z Moonrakeru. P\u0159edejte ho jako hlavni\u010dku X-Api-Key nebo parametr ?apikey=."

msgid "Copy"
msgstr "Kop\u00edrovat"

msgid "Moonraker config \u2014 simple (filename only):"
msgstr "Konfigurace Moonrakeru \u2014 jednoduch\u00e1 (pouze n\u00e1zev souboru):"

msgid "Moonraker config \u2014 rich (filename + estimated time, filament, material):"
msgstr "Konfigurace Moonrakeru \u2014 roz\u0161\u00ed\u0159en\u00e1 (+ odhadovan\u00fd \u010das, filament, materi\u00e1l):"

msgid "Postman test \u2014 POST with all fields:"
msgstr "Test Postman \u2014 POST se v\u0161emi poli:"

msgid "Regenerate key"
msgstr "Obnovit kl\u00ed\u010d"

msgid "Regenerate API key? The old key will stop working immediately."
msgstr "Obnovit API kl\u00ed\u010d? Star\u00fd kl\u00ed\u010d p\u0159estane okam\u017eit\u011b fungovat."

#: app.py flash messages
msgid "Please log in to access this page."
msgstr "Pro p\u0159\u00edstup na tuto str\u00e1nku se pros\u00edm p\u0159ihlaste."

msgid "Admin access required."
msgstr "Vy\u017eadov\u00e1n p\u0159\u00edstup spr\u00e1vce."

msgid "Username and password are required."
msgstr "U\u017eivatelsk\u00e9 jm\u00e9no a heslo jsou povinn\u00e9."

msgid "Passwords do not match."
msgstr "Hesla se neshoduj\u00ed."

msgid "Password must be at least 4 characters."
msgstr "Heslo mus\u00ed m\u00edt alespo\u0148 4 znaky."

msgid "Admin account created. Please log in."
msgstr "Spr\u00e1vcovsk\u00fd \u00fa\u010det vytvo\u0159en. P\u0159ihlaste se pros\u00edm."

msgid "Invalid username or password."
msgstr "Neplatn\u00e9 u\u017eivatelsk\u00e9 jm\u00e9no nebo heslo."

msgid "Logged out."
msgstr "Odhl\u00e1\u0161en\u00ed prob\u011bhlo \u00fasp\u011b\u0161n\u011b."

msgid "Order ID is required."
msgstr "\u010c\u00edslo zak\u00e1zky je povinn\u00e9."

#, python-format
msgid "Order '%(order_id)s' created."
msgstr "Zak\u00e1zka \u201e%(order_id)s\u201c byla vytvo\u0159ena."

#, python-format
msgid "Order ID '%(order_id)s' already exists."
msgstr "\u010c\u00edslo zak\u00e1zky \u201e%(order_id)s\u201c ji\u017e existuje."

msgid "Order not found."
msgstr "Zak\u00e1zka nebyla nalezena."

#, python-format
msgid "Order '%(order_id)s' updated."
msgstr "Zak\u00e1zka \u201e%(order_id)s\u201c byla aktualizov\u00e1na."

#, python-format
msgid "Order '%(order_id)s' deleted."
msgstr "Zak\u00e1zka \u201e%(order_id)s\u201c byla smaz\u00e1na."

msgid "Part name is required."
msgstr "N\u00e1zev d\u00edlu je povinn\u00fd."

#, python-format
msgid "Part '%(part_name)s' added."
msgstr "D\u00edl \u201e%(part_name)s\u201c byl p\u0159id\u00e1n."

msgid "Order or part not found."
msgstr "Zak\u00e1zka nebo d\u00edl nebyl nalezen."

#, python-format
msgid "Part '%(part_name)s' updated."
msgstr "D\u00edl \u201e%(part_name)s\u201c byl aktualizov\u00e1n."

#, python-format
msgid "Part '%(part_name)s' deleted."
msgstr "D\u00edl \u201e%(part_name)s\u201c byl smaz\u00e1n."

msgid "Model name is required."
msgstr "N\u00e1zev modelu je povinn\u00fd."

msgid "Grams must be a number."
msgstr "Gramy mus\u00ed b\u00fdt \u010d\u00edslo."

#, python-format
msgid "Print '%(model_name)s' recorded."
msgstr "Tisk \u201e%(model_name)s\u201c byl zaznamen\u00e1n."

msgid "Print not found."
msgstr "Tisk nebyl nalezen."

#, python-format
msgid "Print '%(model_name)s' updated."
msgstr "Tisk \u201e%(model_name)s\u201c byl aktualizov\u00e1n."

#, python-format
msgid "Print '%(model_name)s' deleted."
msgstr "Tisk \u201e%(model_name)s\u201c byl smaz\u00e1n."

msgid "Please select a part."
msgstr "Pros\u00edm vyberte d\u00edl."

#, python-format
msgid "Print '%(model_name)s' assigned."
msgstr "Tisk \u201e%(model_name)s\u201c byl p\u0159i\u0159azen."

msgid "No printer associated with this print. Edit the print to assign a printer."
msgstr "K tomuto tisku nen\u00ed p\u0159i\u0159azena \u017e\u00e1dn\u00e1 tisk\u00e1rna. Upravte tisk a p\u0159i\u0159a\u010fte tisk\u00e1rnu."

msgid "Printer has no Moonraker URL configured. Edit the printer in admin settings."
msgstr "Tisk\u00e1rna nem\u00e1 nakonfigurovanou URL Moonrakeru. Upravte ji v nastaven\u00ed spr\u00e1vce."

#, python-format
msgid "Status updated to '%(status)s'."
msgstr "Stav byl aktualizov\u00e1n na \u201e%(status)s\u201c."

msgid "Print is still running."
msgstr "Tisk st\u00e1le prob\u00edh\u00e1."

#, python-format
msgid "No matching job found in Moonraker for '%(filename)s'."
msgstr "V Moonrakeru nebyla nalezena odpov\u00eddaj\u00edc\u00ed \u00faloha pro \u201e%(filename)s\u201c."

#, python-format
msgid "Could not reach Moonraker: %(exc)s"
msgstr "Moonraker nen\u00ed dostupn\u00fd: %(exc)s"

msgid "Printer name is required."
msgstr "N\u00e1zev tisk\u00e1rny je povinn\u00fd."

#, python-format
msgid "Printer '%(name)s' added."
msgstr "Tisk\u00e1rna \u201e%(name)s\u201c byla p\u0159id\u00e1na."

#, python-format
msgid "Printer '%(name)s' already exists."
msgstr "Tisk\u00e1rna s n\u00e1zvem \u201e%(name)s\u201c ji\u017e existuje."

msgid "Printer not found."
msgstr "Tisk\u00e1rna nebyla nalezena."

#, python-format
msgid "Printer '%(name)s' updated."
msgstr "Tisk\u00e1rna \u201e%(name)s\u201c byla aktualizov\u00e1na."

#, python-format
msgid "Printer name '%(name)s' already exists."
msgstr "N\u00e1zev tisk\u00e1rny \u201e%(name)s\u201c ji\u017e existuje."

#, python-format
msgid "Printer '%(name)s' deleted."
msgstr "Tisk\u00e1rna \u201e%(name)s\u201c byla smaz\u00e1na."

msgid "Username is required."
msgstr "U\u017eivatelsk\u00e9 jm\u00e9no je povinn\u00e9."

#, python-format
msgid "User '%(username)s' created."
msgstr "U\u017eivatel \u201e%(username)s\u201c byl vytvo\u0159en."

#, python-format
msgid "Username '%(username)s' already exists."
msgstr "U\u017eivatel \u201e%(username)s\u201c ji\u017e existuje."

msgid "User not found."
msgstr "U\u017eivatel nebyl nalezen."

#, python-format
msgid "User '%(username)s' updated."
msgstr "U\u017eivatel \u201e%(username)s\u201c byl aktualizov\u00e1n."

msgid "Cannot delete your own account."
msgstr "Nelze smazat vlastn\u00ed \u00fa\u010det."

#, python-format
msgid "User '%(username)s' deleted."
msgstr "U\u017eivatel \u201e%(username)s\u201c byl smaz\u00e1n."

msgid "API key regenerated."
msgstr "API kl\u00ed\u010d byl obnoven."

msgid "SMTP settings saved."
msgstr "Nastaven\u00ed SMTP bylo ulo\u017eeno."

msgid "Your account has no email address set."
msgstr "V\u00e1\u0161 \u00fa\u010det nem\u00e1 nastavenou e-mailovou adresu."

msgid "SMTP not configured \u2014 fill in host and username first."
msgstr "SMTP nen\u00ed nakonfigur\u00f3v\u00e1no \u2014 nejprve vypln\u011bte server a u\u017eivatelsk\u00e9 jm\u00e9no."

#, python-format
msgid "Test email sent to %(email)s."
msgstr "Testovac\u00ed e-mail byl odeslan na %(email)s."

#, python-format
msgid "Failed to send test email: %(exc)s"
msgstr "Odesl\u00e1n\u00ed testovac\u00edho e-mailu se nezda\u0159ilo: %(exc)s"

"""

dest = r"c:\Users\Admin\Documents\3d-provozni-kniha\translations\cs\LC_MESSAGES\messages.po"
with open(dest, "w", encoding="utf-8") as f:
    f.write(po)

print("messages.po written successfully.")
print(f"  {len([l for l in po.splitlines() if l.startswith('msgid')])} msgid entries")
