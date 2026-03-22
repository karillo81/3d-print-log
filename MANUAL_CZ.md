# Provozní kniha 3D tisku — Uživatelský manuál

**Aplikace:** 3D Print Log
**Jazyk:** Čeština
**Verze schématu databáze:** 3

---

## Obsah

1. [První spuštění a přihlášení](#1-první-spuštění-a-přihlášení)
2. [Navigace a přepínání jazyka](#2-navigace-a-přepínání-jazyka)
3. [Přehled — dashboard zakázek](#3-přehled--dashboard-zakázek)
4. [Zakázky](#4-zakázky)
5. [Díly](#5-díly)
6. [Tisky](#6-tisky)
7. [Přiřazení tisku k zakázce](#7-přiřazení-tisku-k-zakázce)
8. [Kontrola stavu tisku (Moonraker)](#8-kontrola-stavu-tisku-moonraker)
9. [Tiskárny (správce)](#9-tiskárny-správce)
10. [Uživatelé (správce)](#10-uživatelé-správce)
11. [API klíč (správce)](#11-api-klíč-správce)
12. [SMTP — e-mailová oznámení (správce)](#12-smtp--e-mailová-oznámení-správce)
13. [Webhook z Moonrakeru](#13-webhook-z-moonrakeru)
14. [Role uživatelů](#14-role-uživatelů)

---

## 1. První spuštění a přihlášení

### 1.1 První spuštění — vytvoření správcovského účtu

Při úplně prvním spuštění aplikace (databáze neobsahuje žádné uživatele) se automaticky zobrazí stránka **Prvního spuštění**.

**Postup:**

1. Otevřete aplikaci v prohlížeči.
2. Zobrazí se formulář „První spuštění — vytvořte správcovský účet".
3. Zadejte **Uživatelské jméno** (povinné).
4. Zadejte **Heslo** (povinné, minimálně 4 znaky).
5. Zadejte **E-mail** správce (volitelné, ale doporučené).
6. Klikněte na tlačítko **Vytvořit správcovský účet**.
7. Po úspěchu budete přesměrováni na přihlašovací stránku.

> **Poznámka:** Tuto stránku lze zobrazit pouze tehdy, pokud v databázi neexistuje žádný uživatel. Po vytvoření prvního účtu je nedostupná.

---

### 1.2 Přihlášení

1. Na přihlašovací stránce zadejte **Uživatelské jméno**.
2. Zadejte **Heslo**.
3. Klikněte na **Přihlásit se**.
4. Při zadání nesprávných údajů se zobrazí chybová zpráva.

---

### 1.3 Odhlášení

1. V pravém horním rohu navigace klikněte na tlačítko **Odhlásit (vaše jméno)**.
2. Session se ukončí a budete přesměrováni na přihlašovací stránku.

---

## 2. Navigace a přepínání jazyka

### 2.1 Hlavní navigace

V horním pruhu se nacházejí tlačítka:

| Tlačítko | Popis |
|---|---|
| **Zakázky** | Přehled všech zakázek (hlavní stránka) |
| **Tisky** | Přehled všech tisků (nepřiřazené + přiřazené) |
| **Tiskárny** | Správa tiskáren (pouze správce) |
| **Uživatelé** | Správa uživatelů (pouze správce) |
| **API klíč** | Zobrazení a obnovení webhook klíče (pouze správce) |
| **SMTP** | Nastavení e-mailu (pouze správce) |
| **Odhlásit** | Odhlášení ze systému |

---

### 2.2 Přepínání jazyka

V navigaci jsou tlačítka **CZ** a **EN**.

- Kliknutím na **CZ** přepnete rozhraní do češtiny.
- Kliknutím na **EN** přepnete rozhraní do angličtiny.
- Volba se uloží do session a zůstane aktivní po celou dobu přihlášení.

---

## 3. Přehled — dashboard zakázek

Po přihlášení se zobrazí hlavní stránka se statistickými kartami a tabulkou zakázek.

### 3.1 Statistické karty

| Karta | Popis | Akce po kliknutí |
|---|---|---|
| **Celkem zakázek** | Počet všech zakázek v systému | — |
| **Tisky hotové** | Počet tisků se stavem „hotovo" | Přejde na stránku Tisky |
| **Probíhající** | Počet tisků se stavem „probíhá" | Přejde na stránku Tisky |
| **Selhané** | Počet tisků se stavem „selhalo" | Přejde na stránku Tisky |
| **Spotřeba materiálu** | Celkový počet gramů u dokončených tisků | — |
| **Nepřiřazené tisky** | Zobrazí se, pokud existují tisky bez přiřazení | Přejde na stránku Tisky |

Kliknutím na barevnou kartu přejdete na přehled tisků.

### 3.2 Tlačítka na hlavní stránce

- **+ Nová zakázka** — otevře formulář pro vytvoření zakázky.
- **Přiřadit N tisků** — zobrazí se pouze pokud existují nepřiřazené tisky; otevře stránku nepřiřazených tisků.

---

## 4. Zakázky

### 4.1 Přehled zakázek

Tabulka zakázek zobrazuje:
- **Číslo zakázky** — identifikátor zakázky (např. ZAK-2026-042)
- **Název zakázky** — popis zakázky
- **Stav** — otevřeno / probíhá / hotovo / zrušeno
- **Díly** — počet dílů v zakázce
- **Tisky dokončeny** — počet dokončených tisků / celkem tisků
- **Vytvořeno** — datum vytvoření

**Filtrování tabulky:**
Do pole pod záhlavím sloupce (Číslo zakázky, Název zakázky, Stav) zadejte hledaný text. Tabulka se okamžitě filtruje — zobrazí se pouze řádky, které výraz obsahují. Filtry lze kombinovat.

---

### 4.2 Vytvoření nové zakázky

1. Na hlavní stránce klikněte na **+ Nová zakázka**.
2. Vyplňte formulář:
   - **Číslo zakázky** *(povinné)* — unikátní identifikátor, např. `ZAK-2026-042`.
   - **Název zakázky** — stručný popis, např. „Konzoly pro zákazníka X".
   - **Poznámky** — podrobnosti, termíny, požadavky.
3. Klikněte na **Vytvořit zakázku**.
4. Po úspěchu se automaticky zobrazí formulář **Přidat první díl** k nové zakázce.

> **Chyba: „Číslo zakázky již existuje"** — zadané číslo zakázky je již použito. Zvolte jiný identifikátor.

---

### 4.3 Úprava zakázky

1. V tabulce zakázek klikněte na **Upravit** u příslušné zakázky.
2. Upravte libovolná pole:
   - Číslo zakázky, Název zakázky, Stav, Poznámky.
3. Klikněte na **Uložit změny**.

Dostupné stavy zakázky:
- **open** — otevřeno (výchozí)
- **in_progress** — probíhá
- **done** — hotovo
- **cancelled** — zrušeno

---

### 4.4 Smazání zakázky

1. V tabulce zakázek klikněte na **Smazat** u příslušné zakázky.
2. Potvrďte mazání v dialogovém okně (potvrzovací hláška uvede číslo zakázky).

> **Upozornění:** Smazáním zakázky se **odstraní všechny díly** patřící do zakázky. Tisky přiřazené k těmto dílům se stanou **nepřiřazenými**, ale nebudou smazány.

---

### 4.5 Detail zakázky

Kliknutím na **Zobrazit** přejdete na detail zakázky. Na této stránce vidíte:

- Záhlaví zakázky (číslo, název, stav, poznámky, datum)
- **Progress bar** — vizuální ukazatel dokončenosti tisků
- **Díly** — seznam všech dílů zakázky, u každého dílu:
  - Název dílu, požadované množství
  - Počet dokončených vs. celkových tisků
  - Tabulka přiřazených tisků (soubor, stav, tiskárna, spuštěno, doba, gramy)
  - Tlačítka: Upravit, Smazat díl, Přidat tisk
- Tlačítko **+ Přidat díl**

---

## 5. Díly

### 5.1 Přidání dílu k zakázce

1. Na detailu zakázky klikněte na **+ Přidat díl**.
2. Vyplňte formulář:
   - **Název dílu** *(povinné)* — např. „Levý držák".
   - **Požadované množství** — kolik kusů tohoto dílu je třeba (výchozí: 1).
   - **Poznámky** — materiálové požadavky, orientace tisku apod.
3. Klikněte na **Přidat díl**.
4. Vrátíte se na detail zakázky s novým dílem.

---

### 5.2 Úprava dílu

1. Na detailu zakázky klikněte na **Upravit** u příslušného dílu.
2. Upravte název, množství nebo poznámky.
3. Klikněte na **Uložit změny**.

---

### 5.3 Smazání dílu

1. Na detailu zakázky klikněte na **Smazat** u příslušného dílu.
2. Potvrďte smazání.

> **Upozornění:** Smazáním dílu se odstraní vazba mezi tisky a tímto dílem. Tisky samotné zůstanou, ale mohou se stát nepřiřazenými.

---

## 6. Tisky

### 6.1 Přehled tisků

Stránka **Tisky** je rozdělena do dvou sekcí:

#### Nepřiřazená fronta (žluté záhlaví)
Tisky, které ještě nejsou přiřazeny k žádné zakázce ani dílu.
Sloupce: #, Model, Tiskárna, Materiál, Gramy, Stav, Spuštěno, Odh. čas, Poznámky, Akce.
Tlačítka akcí: **Zkontrolovat** (pokud probíhá), **Přiřadit**, **Upravit**, **Smazat**.

#### Přiřazené tisky (zelené záhlaví)
Tisky přiřazené k zakázce a dílu.
Sloupce: #, Model, Zakázka, Díl, Tiskárna, Materiál, Gramy, Stav, Spuštěno, Doba, Odh. čas, Poznámky, Akce.
Tlačítka akcí: **Zkontrolovat** (pokud probíhá), **Upravit**, **Smazat**.

**Filtrování tabulky:**
Pod záhlavím sloupce Model, Tiskárna, Materiál, Stav (a u přiřazené tabulky navíc Zakázka, Díl) jsou pole pro filtrování. Zadejte text — tabulka se okamžitě filtruje. Filtry lze kombinovat.

---

### 6.2 Nový tisk

1. Na stránce Tisky klikněte na **+ Nový tisk**.
2. Vyplňte formulář:

   | Pole | Povinné | Popis |
   |---|---|---|
   | **Model / Název souboru** | Ano | Název souboru nebo modelu (např. `konzola_v3.gcode`) |
   | **Materiál** | Ne | Typ filamentu (PLA, PETG, ABS, TPU, ASA, Nylon, Carbon-PETG…) |
   | **Odhadované gramy** | Ne | Předpokládaná spotřeba materiálu v gramech |
   | **Tiskárna** | Ne | Výběr tiskárny ze seznamu |
   | **Zakázka** | Ne | Přiřazení tisku k zakázce |
   | **Díly** | Ne | Zobrazí se po výběru zakázky — zaškrtněte příslušné díly |
   | **Spuštěno dne** | Ne | Datum a čas spuštění (výchozí: aktuální čas) |
   | **Poznámky** | Ne | Problémy s adhezí, použité podpory apod. |

3. Klikněte na **Spustit / Zaznamenat tisk**.
4. Tisk se vytvoří se stavem **in_progress** (probíhá) a zobrazí se v přehledu.

> **Tip k polím Zakázka a Díly:** Po výběru zakázky z rozbalovacího menu se zobrazí seznam dílů dané zakázky. Zaškrtněte všechny díly, které tento tisk pokrývá (tisk může pokrývat více dílů najednou).

---

### 6.3 Úprava tisku

1. U příslušného tisku klikněte na **Upravit**.
2. Formulář pro úpravu obsahuje navíc:
   - **Stav** — in_progress / done / failed / cancelled
   - **Dokončeno dne** — datum a čas dokončení
   - **Odh. doba tisku / Doba tisku / Celková doba** (jen pro zobrazení, nelze upravit)
3. Upravte požadovaná pole.
4. Klikněte na **Uložit změny**.

> **Automatické nastavení „Dokončeno dne":** Pokud změníte stav na „hotovo", „selhalo" nebo „zrušeno" a pole „Dokončeno dne" necháte prázdné, aplikace automaticky vyplní aktuální datum a čas.

---

### 6.4 Smazání tisku

1. U příslušného tisku klikněte na **Smazat**.
2. Potvrďte smazání v dialogovém okně.

---

## 7. Přiřazení tisku k zakázce

Nepřiřazené tisky lze kdykoli přiřadit k zakázce a dílům.

### 7.1 Postup přiřazení

1. V sekci **Nepřiřazená fronta** klikněte na **Přiřadit** u příslušného tisku.
   - Alternativně použijte tlačítko **Přiřadit N tisků** na hlavním dashboardu.
2. Zobrazí se formulář přiřazení s informacemi o tisku (název souboru, tiskárna, čas spuštění).
3. V rozbalovacím menu **Zakázka** vyberte zakázku.
4. Pod nabídkou zakázek se zobrazí **díly** vybrané zakázky.
5. Zaškrtněte jeden nebo více dílů, které tento tisk pokrývá.
6. Klikněte na **Přiřadit**.
7. Tisk zmizí z nepřiřazené fronty a přesune se do sekce Přiřazené tisky.

> **Tlačítko + Nová zakázka** na formuláři přiřazení umožňuje vytvořit novou zakázku přímo bez opuštění stránky.

> **Upozornění:** Alespoň jeden díl musí být zaškrtnut. Bez výběru dílu fomulář nepůjde odeslat.

---

## 8. Kontrola stavu tisku (Moonraker)

Pokud je tisk přiřazen k tiskárně s nastavenou URL Moonrakeru, lze zkontrolovat skutečný stav přímo z tiskárny.

### 8.1 Ruční kontrola stavu

1. U tisku se stavem **probíhá** se zobrazuje tlačítko **Zkontrolovat**.
2. Kliknutím se odešle dotaz na Moonraker API tiskárny.
3. Aplikace prohledá historii tisku v Moonrakeru (posledních 50 úloh) a najde shodu podle názvu souboru.
4. Pokud je tisk dokončen, aplikace automaticky:
   - Aktualizuje stav tisku (hotovo / selhalo / zrušeno)
   - Zaznamená skutečnou spotřebu materiálu v gramech
   - Zaznamená dobu tisku a celkovou dobu

**Možné výsledky:**
- „Stav byl aktualizován na ‚hotovo'." — tisk byl dokončen
- „Tisk stále probíhá." — tisk ještě neskončil
- „V Moonrakeru nebyla nalezena odpovídající úloha." — soubor nenalezen v historii
- „Moonraker není dostupný: …" — tiskárna není online nebo URL je nesprávná

> **Podmínky pro funkci Zkontrolovat:**
> - Tisk musí mít přiřazenou tiskárnu.
> - Tiskárna musí mít nastavenou **URL Moonrakeru** (správce → Tiskárny → Upravit).

---

## 9. Tiskárny (správce)

Správa tiskáren je dostupná pouze uživatelům s oprávněním správce.

### 9.1 Přehled tiskáren

Přejděte na **Tiskárny** v navigaci. Tabulka zobrazuje:
- Číslo, Název tiskárny, URL Moonrakeru, Aktivní (ano/ne), Naposledy viděna

### 9.2 Přidání tiskárny

1. Na stránce Tiskárny vyplňte formulář v dolní části:
   - **Název tiskárny** *(povinné)* — např. `Mingda1000`.
   - **URL Moonrakeru** *(volitelné)* — adresa API, např. `http://192.168.1.50:7125`.
2. Klikněte na **Přidat tiskárnu**.

> Pokud tiskárna s daným názvem již existuje, zobrazí se chybová zpráva.

### 9.3 Úprava tiskárny

1. V tabulce klikněte na **Upravit** u příslušné tiskárny.
2. Upravte název, URL nebo aktivní stav.
3. Klikněte na **Uložit změny**.

### 9.4 Smazání tiskárny

1. Klikněte na **Smazat** u příslušné tiskárny.
2. Potvrďte smazání.

> Smazání tiskárny neodstraní tisky, které na ní byly zaznamenány.

---

## 10. Uživatelé (správce)

Správa uživatelů je dostupná pouze uživatelům s oprávněním správce.

### 10.1 Přehled uživatelů

Přejděte na **Uživatelé** v navigaci. Tabulka zobrazuje: jméno, e-mail, roli, příznak správce, datum vytvoření.

### 10.2 Přidání uživatele

1. Na stránce Uživatelé vyplňte formulář v dolní části:
   - **Uživatelské jméno** *(povinné)*
   - **E-mail** *(volitelné)* — potřebný pro funkci e-mailových oznámení
   - **Role** *(volitelné)* — libovolný text, např. `operátor`, `manažer`, `audit`
   - **Heslo** *(povinné, min. 4 znaky)*
   - **Oprávnění správce** — zaškrtnutí udělí přístup ke správcovským sekcím
2. Klikněte na **Vytvořit uživatele**.

### 10.3 Úprava uživatele

1. Klikněte na **Upravit** u příslušného uživatele.
2. Upravte uživatelské jméno, e-mail, roli nebo oprávnění správce.
3. Chcete-li změnit heslo, zadejte nové heslo do pole **Nové heslo** (min. 4 znaky).
4. Chcete-li heslo zachovat, nechte pole prázdné.
5. Klikněte na **Uložit změny**.

### 10.4 Smazání uživatele

1. Klikněte na **Smazat** u příslušného uživatele.
2. Potvrďte smazání.

> **Omezení:** Vlastní účet nelze smazat.

### 10.5 Role uživatelů

Role je libovolný textový štítek. Speciální chování má pouze role **`audit`**:

| Role | Chování |
|---|---|
| *(libovolná)* | Přístup do aplikace, správa zakázek, dílů a tisků |
| správce (`is_admin = ano`) | Navíc přístup k Tiskárnám, Uživatelům, API klíči, SMTP |
| `audit` + e-mail nastaven | Automaticky dostává e-mailová oznámení při příchodu nového tisku přes webhook |

---

## 11. API klíč (správce)

### 11.1 Zobrazení API klíče

1. Přejděte na **API klíč** v navigaci.
2. Klíč se zobrazí na stránce. Kliknutím na **Kopírovat** ho zkopírujete do schránky.
3. Na stránce jsou také ukázkové konfigurace pro Moonraker (jednoduchá i rozšířená varianty) a příklad pro testování přes Postman.

### 11.2 Obnovení API klíče

1. Na stránce API klíč klikněte na **Obnovit klíč**.
2. Potvrďte obnovení v dialogovém okně.
3. Nový klíč se vygeneruje a **starý klíč přestane okamžitě fungovat**.

> Po obnovení klíče je nutné aktualizovat konfiguraci Moonrakeru s novým klíčem.

---

## 12. SMTP — e-mailová oznámení (správce)

E-mailová oznámení se odesílají uživatelům s rolí `audit` a nastaveným e-mailem při příchodu nového tisku přes webhook.

### 12.1 Nastavení SMTP

1. Přejděte na **SMTP** v navigaci.
2. Vyplňte pole:

   | Pole | Popis |
   |---|---|
   | **Server SMTP** | Adresa SMTP serveru, např. `smtp.gmail.com` |
   | **Port** | Číslo portu, např. `587` (STARTTLS) nebo `465` (SSL) |
   | **Uživatel / adresa** | Přihlašovací jméno k SMTP (e-mailová adresa) |
   | **Heslo** | Heslo k SMTP účtu (ponechte prázdné pro zachování stávajícího) |
   | **Adresa odesílatele** | Volitelné; pokud prázdné, použije se uživatelské jméno |
   | **Použít STARTTLS** | Zaškrtněte pro port 587; nezaškrtávejte pro přímé SSL |

3. Klikněte na **Uložit nastavení**.

### 12.2 Odeslání testovacího e-mailu

1. Po uložení nastavení klikněte na **Odeslat testovací e-mail**.
2. Testovací zpráva se odešle na e-mail přihlášeného správce.
3. Podmínky: správce musí mít nastaven e-mail ve svém profilu a SMTP musí být nakonfigurováno.

---

## 13. Webhook z Moonrakeru

Aplikace přijímá automatická oznámení ze Moonrakeru při zahájení tisku.

### 13.1 Jak webhook funguje

- Moonraker odešle HTTP POST na endpoint `/api/webhook`.
- Požadavek musí obsahovat **API klíč** — buď jako hlavičku `X-Api-Key`, nebo jako parametr `?apikey=`.
- Aplikace automaticky:
  - Vytvoří záznam nového tisku se stavem „probíhá"
  - Zaznamená odhadovaný čas, spotřebu filamentu a typ materiálu
  - Zaregistruje tiskárnu pokud ještě neexistuje
  - Odešle e-mailové notifikace uživatelům s rolí `audit`

### 13.2 Konfigurace Moonrakeru

Na stránce **API klíč** jsou připravené konfigurační bloky pro vložení do konfiguračního souboru Moonrakeru:

- **Jednoduchá konfigurace** — odesílá pouze název souboru.
- **Rozšířená konfigurace** — odesílá navíc odhadovaný čas, množství filamentu a typ materiálu.

**Doporučený postup:**
1. Zkopírujte API klíč ze stránky **API klíč**.
2. Zkopírujte konfigurační blok (rozšířená varianta je doporučena).
3. Vložte ho do souboru `moonraker.conf` na tiskárně.
4. Nahraďte IP adresu aplikace skutečnou adresou serveru.
5. Restartujte Moonraker.

---

## 14. Role uživatelů

### Přehled oprávnění

| Funkce | Běžný uživatel | Správce |
|---|---|---|
| Přihlášení | ✓ | ✓ |
| Zakázky (zobrazení, vytvoření, úprava, smazání) | ✓ | ✓ |
| Díly (přidání, úprava, smazání) | ✓ | ✓ |
| Tisky (nový, přiřazení, úprava, smazání) | ✓ | ✓ |
| Kontrola stavu přes Moonraker | ✓ | ✓ |
| Přepínání jazyka | ✓ | ✓ |
| Správa tiskáren | — | ✓ |
| Správa uživatelů | — | ✓ |
| API klíč (zobrazení, obnovení) | — | ✓ |
| SMTP nastavení | — | ✓ |
| Příjem e-mailových notifikací | role `audit` + e-mail | role `audit` + e-mail |

---

## Slovníček pojmů

| Anglický termín (v UI) | Český překlad | Popis |
|---|---|---|
| Order | Zakázka | Projekt nebo objednávka zákazníka |
| Part | Díl | Konkrétní součástka v rámci zakázky |
| Print | Tisk | Jeden tiskový job (jeden soubor na jedné tiskárně) |
| Printer | Tiskárna | Fyzická 3D tiskárna (s volitelnou integrací Moonraker) |
| in_progress | probíhá | Tisk byl spuštěn, výsledek zatím není znám |
| done | hotovo | Tisk byl úspěšně dokončen |
| failed | selhalo | Tisk selhal (chyba tisku, adheze apod.) |
| cancelled | zrušeno | Tisk byl ručně zrušen |
| unassigned | nepřiřazeno | Tisk bez vazby na zakázku nebo díl |
| Moonraker | Moonraker | API rozhraní tiskáren Klipper; umožňuje vzdálené sledování |
| Webhook | Webhook | Automatické HTTP oznámení z Moonrakeru do aplikace |
| audit | audit | Role uživatele pro zasílání e-mailových notifikací |

---

*Manuál byl vytvořen pro aplikaci 3D Print Log – Provozní kniha 3D tisku.*
