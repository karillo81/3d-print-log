#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Writes the complete Czech messages.po with REAL UTF-8 characters (no escape sequences)

po = """# Czech translations for 3D Print Log.
# Copyright (C) 2026
#
msgid ""
msgstr ""
"Project-Id-Version: 3d-provozni-kniha\\n"
"Report-Msgid-Bugs-To: \\n"
"POT-Creation-Date: 2026-03-21 23:07+0100\\n"
"PO-Revision-Date: 2026-03-21 23:07+0100\\n"
"Last-Translator: \\n"
"Language: cs\\n"
"Language-Team: cs\\n"
"Plural-Forms: nplurals=3; plural=((n==1) ? 0 : (n>=2 && n<=4) ? 1 : 2);\\n"
"MIME-Version: 1.0\\n"
"Content-Type: text/plain; charset=utf-8\\n"
"Content-Transfer-Encoding: 8bit\\n"
"Generated-By: Babel 2.18.0\\n"

#: navigation
msgid "Orders"
msgstr "Zakázky"

msgid "Prints"
msgstr "Tisky"

msgid "Printers"
msgstr "Tiskárny"

msgid "Users"
msgstr "Uživatelé"

msgid "API Key"
msgstr "API klíč"

msgid "SMTP"
msgstr "SMTP"

msgid "Logout (%(u)s)"
msgstr "Odhlásit (%(u)s)"

#: login / setup
msgid "Print Log"
msgstr "Provozní kniha"

msgid "First-time setup \u2014 create admin account"
msgstr "První spuštění \u2014 vytvořte správcovský účet"

msgid "Username"
msgstr "Uživatelské jméno"

msgid "Password"
msgstr "Heslo"

msgid "Confirm password"
msgstr "Potvrdit heslo"

msgid "Admin username"
msgstr "Jméno správce"

msgid "Email"
msgstr "E-mail"

msgid "Log in"
msgstr "Přihlásit se"

msgid "Create admin account"
msgstr "Vytvořit správcovský účet"

#: common actions
msgid "Save changes"
msgstr "Uložit změny"

msgid "Cancel"
msgstr "Zrušit"

msgid "Edit"
msgstr "Upravit"

msgid "Delete"
msgstr "Smazat"

msgid "View"
msgstr "Zobrazit"

msgid "Assign"
msgstr "Přiřadit"

msgid "Check"
msgstr "Zkontrolovat"

msgid "Notes"
msgstr "Poznámky"

msgid "Status"
msgstr "Stav"

msgid "Actions"
msgstr "Akce"

msgid "Active"
msgstr "Aktivní"

msgid "yes"
msgstr "ano"

msgid "no"
msgstr "ne"

#: statuses
msgid "in progress"
msgstr "probíhá"

msgid "done"
msgstr "hotovo"

msgid "failed"
msgstr "selhalo"

msgid "cancelled"
msgstr "zrušeno"

msgid "open"
msgstr "otevřeno"

msgid "In Progress"
msgstr "Probíhá"

msgid "Done"
msgstr "Hotovo"

msgid "Failed"
msgstr "Selhalo"

msgid "Cancelled"
msgstr "Zrušeno"

#: orders
msgid "Total orders"
msgstr "Celkem zakázek"

msgid "Prints done"
msgstr "Tisky hotové"

msgid "In progress"
msgstr "Probíhající"

msgid "Material used"
msgstr "Spotřeba materiálu"

msgid "Unassigned prints"
msgstr "Nepřiřazené tisky"

msgid "+ New Order"
msgstr "+ Nová zakázka"

msgid "Assign %(n)s print"
msgstr "Přiřadit %(n)s tisk"

msgid "Assign %(n)s prints"
msgstr "Přiřadit %(n)s tisků"

msgid "Order ID"
msgstr "Číslo zakázky"

msgid "Order Name"
msgstr "Název zakázky"

msgid "Parts"
msgstr "Díly"

msgid "Created"
msgstr "Vytvořeno"

msgid "New Order"
msgstr "Nová zakázka"

msgid "Edit Order"
msgstr "Upravit zakázku"

msgid "Create order"
msgstr "Vytvořit zakázku"

msgid "e.g. ZAK-2026-042"
msgstr "např. ZAK-2026-042"

msgid "e.g. Brackets for customer X"
msgstr "např. Konzoly pro zákazníka X"

msgid "Customer details, deadline, etc."
msgstr "Informace o zákazníkovi, termín apod."

msgid "+ Add Part"
msgstr "+ Přidat díl"

msgid "Delete order %(id)s? Parts will be deleted, prints will become unassigned."
msgstr "Smazat zakázku %(id)s? Díly budou odstraněny, tisky budou nepřiřazeny."

msgid "No orders yet. Hit + New Order to create one."
msgstr "Zatím žádné zakázky. Klikněte na + Nová zakázka."

msgid "No parts in this order yet. Hit + Add Part to add one."
msgstr "Zatím žádné díly. Klikněte na + Přidat díl."

msgid "No prints linked to this part yet."
msgstr "K tomuto dílu zatím nejsou přiřazeny žádné tisky."

msgid "File"
msgstr "Soubor"

msgid "Started"
msgstr "Spuštěno"

msgid "Duration"
msgstr "Doba"

msgid "Grams"
msgstr "Gramy"

#: parts
msgid "New Part"
msgstr "Nový díl"

msgid "Edit Part"
msgstr "Upravit díl"

msgid "Add Part to %(order)s"
msgstr "Přidat díl k zakázce %(order)s"

msgid "Part name"
msgstr "Název dílu"

msgid "Quantity needed"
msgstr "Požadované množství"

msgid "e.g. Left bracket"
msgstr "např. Levé ucho"

msgid "Material requirements, orientation, etc."
msgstr "Požadavky na materiál, orientace apod."

msgid "Add part"
msgstr "Přidat díl"

#: prints
msgid "All Prints"
msgstr "Všechny tisky"

msgid "+ New Print"
msgstr "+ Nový tisk"

msgid "Model"
msgstr "Model"

msgid "Order"
msgstr "Zakázka"

msgid "Part"
msgstr "Díl"

msgid "Printer"
msgstr "Tiskárna"

msgid "Material"
msgstr "Materiál"

msgid "Est. Time"
msgstr "Odh. čas"

msgid "Record New Print"
msgstr "Zaznamenat nový tisk"

msgid "Edit Print #%(id)s"
msgstr "Upravit tisk č. %(id)s"

msgid "Model / File name"
msgstr "Model / Název souboru"

msgid "Estimated grams"
msgstr "Odhadované gramy"

msgid "Assign to part"
msgstr "Přiřadit k dílu"

msgid "Started at"
msgstr "Spuštěno dne"

msgid "Finished at"
msgstr "Dokončeno dne"

msgid "Est. duration"
msgstr "Odh. doba tisku"

msgid "Print duration"
msgstr "Doba tisku"

msgid "Total duration"
msgstr "Celková doba"

msgid "Layer adhesion issues, supports used, etc."
msgstr "Problémy s adhezí, použité podpory apod."

msgid "Start / Record print"
msgstr "Spustit / Zaznamenat tisk"

msgid "e.g. bracket_v3.gcode"
msgstr "např. konzola_v3.gcode"

msgid "e.g. PLA, PETG, ABS"
msgstr "např. PLA, PETG, ABS"

msgid "e.g. 85.5"
msgstr "např. 85,5"

msgid "\u2014 none \u2014"
msgstr "\u2014 žádná \u2014"

msgid "\u2014 unassigned \u2014"
msgstr "\u2014 nepřiřazeno \u2014"

msgid "Unassigned Prints"
msgstr "Nepřiřazené tisky"

msgid "These prints are not linked to any order/part. Assign them to track progress."
msgstr "Tyto tisky nejsou přiřazeny k žádné zakázce/dílu. Přiřaďte je pro sledování průběhu."

msgid "All prints are assigned. Nothing to do here."
msgstr "Všechny tisky jsou přiřazeny. Zde není co dělat."

msgid "No prints recorded yet."
msgstr "Zatím žádné tisky."

msgid "Delete this record?"
msgstr "Smazat tento záznam?"

msgid "Assign Print #%(id)s"
msgstr "Přiřadit tisk č. %(id)s"

msgid "\u2014 select order \u2014"
msgstr "\u2014 vyberte zakázku \u2014"

msgid "\u2014 select part \u2014"
msgstr "\u2014 vyberte díl \u2014"

#: printers
msgid "Add printer"
msgstr "Přidat tiskárnu"

msgid "Printer name"
msgstr "Název tiskárny"

msgid "Moonraker URL"
msgstr "URL Moonrakeru"

msgid "Last seen"
msgstr "Naposledy viděna"

msgid "Delete printer %(name)s?"
msgstr "Smazat tiskárnu %(name)s?"

msgid "Edit Printer"
msgstr "Upravit tiskárnu"

msgid "\u2014 not configured \u2014"
msgstr "\u2014 nenakonfigurováno \u2014"

msgid "e.g. Mingda1000"
msgstr "např. Mingda1000"

msgid "e.g. http://192.168.1.50:7125"
msgstr "např. http://192.168.1.50:7125"

#: users
msgid "Add user"
msgstr "Přidat uživatele"

msgid "Role"
msgstr "Role"

msgid "Admin privileges"
msgstr "Oprávnění správce"

msgid "Create user"
msgstr "Vytvořit uživatele"

msgid "Admin"
msgstr "Správce"

msgid "you"
msgstr "vy"

msgid "Delete user %(name)s?"
msgstr "Smazat uživatele %(name)s?"

msgid "Edit User"
msgstr "Upravit uživatele"

msgid "New password"
msgstr "Nové heslo"

msgid "Leave blank to keep current"
msgstr "Ponechte prázdné pro zachování stávajícího"

msgid "e.g. operator, manager"
msgstr "např. operátor, manažer"

#: smtp
msgid "SMTP / Email Settings"
msgstr "Nastavení SMTP / e-mailu"

msgid "Emails are sent to every user whose role is audit and who has an email address set. Notifications are triggered automatically when a new print arrives via the webhook."
msgstr "E-maily jsou odesílány každému uživateli s rolí „audit", který má nastavenou e-mailovou adresu. Oznámení jsou spuštěna automaticky při příchodu nového tisku přes webhook."

msgid "SMTP host"
msgstr "Server SMTP"

msgid "Port"
msgstr "Port"

msgid "Username / address"
msgstr "Uživatel / adresa"

msgid "leave blank to keep current"
msgstr "ponechte prázdné pro zachování stávajícího"

msgid "From address"
msgstr "Adresa odesílatele"

msgid "optional, defaults to username"
msgstr "volitelné, výchozí je uživatelské jméno"

msgid "Use STARTTLS (recommended for port 587)"
msgstr "Použít STARTTLS (doporučeno pro port 587)"

msgid "Save settings"
msgstr "Uložit nastavení"

msgid "Send test email"
msgstr "Odeslat testovací e-mail"

msgid "Sends a test message to your own account email"
msgstr "Odešle testovací zprávu na váš e-mail"

msgid "Save settings above before testing."
msgstr "Nejprve uložte nastavení výše."

msgid "no email set on your account"
msgstr "e-mail není nastaven"

#: api key page
msgid "Webhook API Key"
msgstr "Webhook API klíč"

msgid "Use this key to authenticate Moonraker webhook requests. Pass it as X-Api-Key header or ?apikey= query parameter."
msgstr "Tento klíč slouží k ověřování webhook požadavků z Moonrakeru. Předejte ho jako hlavičku X-Api-Key nebo parametr ?apikey=."

msgid "Copy"
msgstr "Kopírovat"

msgid "Moonraker config \u2014 simple (filename only):"
msgstr "Konfigurace Moonrakeru \u2014 jednoduchá (pouze název souboru):"

msgid "Moonraker config \u2014 rich (filename + estimated time, filament, material):"
msgstr "Konfigurace Moonrakeru \u2014 rozšířená (+ odhadovaný čas, filament, materiál):"

msgid "Postman test \u2014 POST with all fields:"
msgstr "Test Postman \u2014 POST se všemi poli:"

msgid "Regenerate key"
msgstr "Obnovit klíč"

msgid "Regenerate API key? The old key will stop working immediately."
msgstr "Obnovit API klíč? Starý klíč přestane okamžitě fungovat."

#: app.py flash messages
msgid "Please log in to access this page."
msgstr "Pro přístup na tuto stránku se prosím přihlaste."

msgid "Admin access required."
msgstr "Vyžadován přístup správce."

msgid "Username and password are required."
msgstr "Uživatelské jméno a heslo jsou povinné."

msgid "Passwords do not match."
msgstr "Hesla se neshodují."

msgid "Password must be at least 4 characters."
msgstr "Heslo musí mít alespoň 4 znaky."

msgid "Admin account created. Please log in."
msgstr "Správcovský účet vytvořen. Přihlaste se prosím."

msgid "Invalid username or password."
msgstr "Neplatné uživatelské jméno nebo heslo."

msgid "Logged out."
msgstr "Odhlášení proběhlo úspěšně."

msgid "Order ID is required."
msgstr "Číslo zakázky je povinné."

#, python-format
msgid "Order '%(order_id)s' created."
msgstr "Zakázka „%(order_id)s" byla vytvořena."

#, python-format
msgid "Order ID '%(order_id)s' already exists."
msgstr "Číslo zakázky „%(order_id)s" již existuje."

msgid "Order not found."
msgstr "Zakázka nebyla nalezena."

#, python-format
msgid "Order '%(order_id)s' updated."
msgstr "Zakázka „%(order_id)s" byla aktualizována."

#, python-format
msgid "Order '%(order_id)s' deleted."
msgstr "Zakázka „%(order_id)s" byla smazána."

msgid "Part name is required."
msgstr "Název dílu je povinný."

#, python-format
msgid "Part '%(part_name)s' added."
msgstr "Díl „%(part_name)s" byl přidán."

msgid "Order or part not found."
msgstr "Zakázka nebo díl nebyl nalezen."

#, python-format
msgid "Part '%(part_name)s' updated."
msgstr "Díl „%(part_name)s" byl aktualizován."

#, python-format
msgid "Part '%(part_name)s' deleted."
msgstr "Díl „%(part_name)s" byl smazán."

msgid "Model name is required."
msgstr "Název modelu je povinný."

msgid "Grams must be a number."
msgstr "Gramy musí být číslo."

#, python-format
msgid "Print '%(model_name)s' recorded."
msgstr "Tisk „%(model_name)s" byl zaznamenán."

msgid "Print not found."
msgstr "Tisk nebyl nalezen."

#, python-format
msgid "Print '%(model_name)s' updated."
msgstr "Tisk „%(model_name)s" byl aktualizován."

#, python-format
msgid "Print '%(model_name)s' deleted."
msgstr "Tisk „%(model_name)s" byl smazán."

msgid "Please select a part."
msgstr "Prosím vyberte díl."

#, python-format
msgid "Print '%(model_name)s' assigned."
msgstr "Tisk „%(model_name)s" byl přiřazen."

msgid "No printer associated with this print. Edit the print to assign a printer."
msgstr "K tomuto tisku není přiřazena žádná tiskárna. Upravte tisk a přiřaďte tiskárnu."

msgid "Printer has no Moonraker URL configured. Edit the printer in admin settings."
msgstr "Tiskárna nemá nakonfigurovanou URL Moonrakeru. Upravte ji v nastavení správce."

#, python-format
msgid "Status updated to '%(status)s'."
msgstr "Stav byl aktualizován na „%(status)s"."

msgid "Print is still running."
msgstr "Tisk stále probíhá."

#, python-format
msgid "No matching job found in Moonraker for '%(filename)s'."
msgstr "V Moonrakeru nebyla nalezena odpovídající úloha pro „%(filename)s"."

#, python-format
msgid "Could not reach Moonraker: %(exc)s"
msgstr "Moonraker není dostupný: %(exc)s"

msgid "Printer name is required."
msgstr "Název tiskárny je povinný."

#, python-format
msgid "Printer '%(name)s' added."
msgstr "Tiskárna „%(name)s" byla přidána."

#, python-format
msgid "Printer '%(name)s' already exists."
msgstr "Tiskárna s názvem „%(name)s" již existuje."

msgid "Printer not found."
msgstr "Tiskárna nebyla nalezena."

#, python-format
msgid "Printer '%(name)s' updated."
msgstr "Tiskárna „%(name)s" byla aktualizována."

#, python-format
msgid "Printer name '%(name)s' already exists."
msgstr "Název tiskárny „%(name)s" již existuje."

#, python-format
msgid "Printer '%(name)s' deleted."
msgstr "Tiskárna „%(name)s" byla smazána."

msgid "Username is required."
msgstr "Uživatelské jméno je povinné."

#, python-format
msgid "User '%(username)s' created."
msgstr "Uživatel „%(username)s" byl vytvořen."

#, python-format
msgid "Username '%(username)s' already exists."
msgstr "Uživatel „%(username)s" již existuje."

msgid "User not found."
msgstr "Uživatel nebyl nalezen."

#, python-format
msgid "User '%(username)s' updated."
msgstr "Uživatel „%(username)s" byl aktualizován."

msgid "Cannot delete your own account."
msgstr "Nelze smazat vlastní účet."

#, python-format
msgid "User '%(username)s' deleted."
msgstr "Uživatel „%(username)s" byl smazán."

msgid "API key regenerated."
msgstr "API klíč byl obnoven."

msgid "SMTP settings saved."
msgstr "Nastavení SMTP bylo uloženo."

msgid "Your account has no email address set."
msgstr "Váš účet nemá nastavenou e-mailovou adresu."

msgid "SMTP not configured \u2014 fill in host and username first."
msgstr "SMTP není nakonfigurováno \u2014 nejprve vyplňte server a uživatelské jméno."

#, python-format
msgid "Test email sent to %(email)s."
msgstr "Testovací e-mail byl odeslán na %(email)s."

#, python-format
msgid "Failed to send test email: %(exc)s"
msgstr "Odeslání testovacího e-mailu se nezdařilo: %(exc)s"

"""

dest = r"c:\Users\Admin\Documents\3d-provozni-kniha\translations\cs\LC_MESSAGES\messages.po"
with open(dest, "w", encoding="utf-8") as f:
    f.write(po)

# Verify no escape sequences leaked in
leaked = [i+1 for i, line in enumerate(po.splitlines()) if r'\u00' in line or r'\u010' in line or r'\u017' in line]
if leaked:
    print(f"WARNING: raw escape sequences found on lines: {leaked}")
else:
    print("OK: no raw unicode escapes in output")
print("messages.po written successfully.")
