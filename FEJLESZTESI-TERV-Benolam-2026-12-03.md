# Benolám CRM — fejlesztési terv

**Dátum:** 2026-12-03 (átdolgozva: 2026-12-04)
**Alap:** [AUDIT-Benolam-karbantarthatosag-2026-12-03.md](./AUDIT-Benolam-karbantarthatosag-2026-12-03.md)
**Érintett repó:** `Soborbo/Benolam`

## Döntés: célzott javítás, nem újraírás

**Ne írjuk újra, hanem javítsuk célzottan, kb. 7–9 nap alatt, négy fázisban.** Úgy hagyni sem érdemes, mert a `next` és a `better-auth` kritikus sebezhetősége miatt az első fázis mindenképp kell.

### Miért nem újraírás

- **Ami egy újraírásnál a legdrágább és legkockázatosabb, az már jó:** az adatbázis-réteg, a jogosultságkezelés, a naplózás, a webhookok és a típusok.
- **A gondok helyben javíthatók:** másolt kód, halott fájlok, hiányzó tesztek. Ezek nem tervezési hibák, hanem takarítási adósság.
- **Egy újraírás 2–3 hónap lenne,** közben az élő rendszer (lead-webhookok, rendelések) párhuzamosan futna, és ugyanazokat az üzleti szabályokat (árazás, státuszok) újra le kellene írni, tesztek nélkül.

## Alapfeltevés: a kódot AI-agent tartja karban

A cégnél senki nem olvas kódot; a fejlesztést és a javítást AI-agent végzi. Ez átrendezi a prioritásokat:

- **Kevésbé fontos:** a fájlméret önmagában (a 200 soros szabály), a dokumentáció emberi olvashatósága, a nevek nyelvi egysége.
- **Ugyanúgy fontos:**
  - a biztonsági frissítés;
  - a halott kód, mert az agent is a halott példányt módosíthatja;
  - a duplikáció, mert az agent is csak az egyik példányt javítja ki;
  - az egy helyre gyűjtött doménszabályok, mert minden session elölről térképezi fel a kódot.
- **Fontosabb lesz:** a tesztek. Emberi kódátnézés nincs, ezért csak a tesztek jelzik, ha az agent valamit elront. Az árszámításra most egyetlen teszt sincs.

## A terv

| Fázis | Mit | Idő | Eredmény |
|---|---|---|---|
| **1. Biztonság és takarítás** | `next` és `better-auth` frissítése; a kb. 3000 sor halott kód és a 94 nem használt fordítási kulcs törlése; az éles adatbázist igénylő két teszt különválasztása (`test:integration`); a README hibáinak javítása (Better Auth, nem Cloudflare Access) | 2 nap | Biztonságos, kb. 8,5%-kal kisebb kódbázis, megbízhatóan zöld tesztek |
| **2. Védőháló (tesztek)** | Unit tesztek a `lib/pricing/*`-hoz; az űrlapokban maradt árszámítás (m², csavar, szállítás) átköltöztetése a `lib/pricing`-ba, tesztekkel; a CI `build` jobja is futtasson unit tesztet; teszt, amely ellenőrzi, hogy a menü- és az API-jogosultságok egyeznek | 2–3 nap | Az agent hibái a teszten akadnak fenn, nem az ügyfélnél |
| **3. Egy helyen a domén** | Státuszok és termékek megjelenítése (szín, ikon) a `config/`-ba, a 10 helyi másolat kiváltása; a két jogosultsági rendszer összekötése; termékűrlap-választás registryből | 2–3 nap | Új termék vagy státusz egy helyen vehető fel; fél–1 nap a mostani 1,5–3 helyett |
| **4. Duplikációk összevonása** | Asztali és mobil oldalsáv; leads és submissions oldal; a kétszer meglévő irányítószám-tábla | 1–1,5 nap | Kb. 500 sorral kevesebb, nincs „csak az egyik példány javult ki” hiba |

**Összesen kb. 7–9 fejlesztői nap.**

Minden fázis külön PR-okban megy, mindegyik után lefut a build és a tesztek. A 3. és 4. fázis PR-jait a felületen kézzel is ki kell próbálni, mert UI-tesztek nincsenek.

### Ami kimaradt az eredeti tervből, és miért

| Tétel | Miért maradt ki |
|---|---|
| Nagy fájlok bontása pusztán a sorszám miatt (rendelés-űrlap, `orders.ts` repository) | Az agent a nagy fájlt is el tudja olvasni; a kockázatot a duplikáció és a tesztek hiánya okozza, nem a méret |
| Maradék nyers `fetch`-ek egységesítése, `HttpError` helper | Kényelmi javítás, nem okoz hibát; érinti az adott fájlt, akkor menet közben megcsinálható |
| A gyökérbeli `.md` fájlok összevonása | Emberi olvasónak szólna; a README-ben lévő téves információt az 1. fázis javítja |
| Kódba írt magyar UI-szövegek kiszervezése | Csak akkor kell, ha marad az angol felület (lásd nyitott döntések) |

## Nyitott döntések (a tulajdonosé)

1. **Kell-e az angol felület?** Ha nem, az angol nyelv megszüntethető, és a kb. 390 kódba írt magyar szöveggel nincs teendő. Ha igen, a kiszervezés 1–2 nap. Mivel a felhasználók magyarok, a megszüntetés a javaslat.
2. **A 200 soros szabály a Benolam `CLAUDE.md`-jében.** Az új alapfeltevés mellett ez inkább irányelv, mint kötelező szabály. A `CLAUDE.md` fejléce szerint kézzel nem módosítandó, ezért erről a tulajdonos döntsön.
3. **Mi legyen a `BenolamD1` repóval?** Üres, a rendszer a `Benolam` repóban él. Ha nincs vele terv, törölhető vagy archiválható; ekkor az audit és ez a terv átkerülhet a `Benolam` repóba.

## Átadás egy másik agentnek

A kész prompt az 1. fázishoz: [AGENT-PROMPT.md](./AGENT-PROMPT.md).

**Források ebben a repóban:**
- `AUDIT-Benolam-karbantarthatosag-2026-12-03.md` — megállapítások, indoklás, módszertan. (A karbantarthatósági pontszámok emberi fejlesztőt feltételeztek; a prioritásokat ez a terv rendezi át.)
- `audit-data/NYERS-ADATOK.md` — a számok mögötti teljes listák (200 sor fölötti fájlok, halott kód, duplikációs párok, státusz-térképek, `role ===` vizsgálatok, termék-slug előfordulások, kódba írt magyar szöveg fájlonként, nyers `fetch`-ek, `npm audit`), a reprodukáló parancsokkal együtt.
- `audit-data/dup.py` — a duplikáció-mérő script: `python3 audit-data/dup.py <Benolam-repó útvonala>`.

**Az audit állapota:** `Soborbo/Benolam`, `main`, commit `36f2f83` (2026-08-14). Ha a `main` azóta változott, előbb a nyers adatokat érdemes újragenerálni.

**Amire figyelni kell a Benolam repóban (a saját `CLAUDE.md`-je alapján):**
- Csak indokolt esetben módosítandó: `app/api/webhooks/lead/route.ts` (élő lead-gen integrációk), a már lefuttatott `migrations/00*.sql` fájlok (új migráció új fájlba), `lib/auth/better-auth.ts`.
- Minden módosítás után `npm run build`. Szabályok: nincs `any`, nincs üres `catch`, `console.error` minden hibánál, max. 200 sor/fájl.
- A `tests/unit/config-registry.test.ts` és a `tests/unit/migrations/schema-consistency.test.ts` remote D1-et kérdez (`wrangler d1 execute --remote`), hitelesítés nélkül elbukik — ez nem regresszió.
- A `lib/db/repositories/orders.ts` egy valódi NUL bájtot tartalmaz (76. sor), ezért a `grep` binárisnak látja: `grep -a`-val keress benne.
- A halott-kód lista import-kereséssel készült; törlés előtt érdemes még egyszer rákeresni (pl. dinamikus `import()` miatt), és utána buildelni.
