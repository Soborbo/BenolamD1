# Prompt a következő agentnek

Az alábbi szöveget egy az egyben be lehet másolni egy új Claude Code sessionbe. A sessionhez csatold a `Soborbo/Benolam` repót (írási joggal) és a `Soborbo/BenolamD1` repót (olvasásra).

---

```
Feladat: a Benolám CRM (Soborbo/Benolam repó) fejlesztési tervének 1. fázisát kell végrehajtanod.

## Kontextus – ezt olvasd el először

A Soborbo/BenolamD1 repó `ccr-bc390767-rwe7hr` ágán van egy kész audit és fejlesztési terv. Mielőtt bármihez hozzányúlsz, olvasd el őket ebben a sorrendben:

1. FEJLESZTESI-TERV-Benolam-2026-12-03.md – a döntés (nem újraírás, hanem célzott javítás), az alapfeltevés, a 4 fázis és az „Átadás” szakasz figyelmeztetései.
2. AUDIT-Benolam-karbantarthatosag-2026-12-03.md – a megállapítások és az indoklásuk.
3. audit-data/NYERS-ADATOK.md – a pontos fájllisták és a parancsok, amikkel előálltak.
4. audit-data/dup.py – a duplikáció-mérő script.

Fontos alapfeltevés: a cégnél senki nem olvas kódot, a karbantartást AI-agentek végzik. Emberi kódátnézés nincs, ezért a tesztek az egyetlen védőháló: minden állítást (pl. „ez a fájl nincs használva”, „a frissítés nem tört el semmit”) futtatással vagy kereséssel igazolj, ne feltételezésből. A fájlok sorszám miatti bontása nem cél; a duplikáció, a halott kód és a tesztek hiánya az.

Az audit a Benolam repó `main` ágának `36f2f83` commitján készült. Először nézd meg, változott-e azóta a `main`. Ha igen, futtasd újra a NYERS-ADATOK.md parancsait, és a friss eredménnyel dolgozz.

Utána olvasd el a Benolam repó saját CLAUDE.md-jét, és tartsd be. Különösen:
- Indok nélkül nem módosítható: app/api/webhooks/lead/route.ts, migrations/00*.sql, lib/auth/better-auth.ts.
- Minden módosítás után `npm run build` (ha nem fut Cloudflare-környezet nélkül, akkor legalább `npx tsc --noEmit` és `npx eslint .`).
- Nincs `any`, nincs üres catch, console.error minden hibánál, max. 200 sor/fájl.

## Az 1. fázis teendői (mindegyik külön commit, ideálisan külön PR)

1. Függőségfrissítés: a `next` és a `better-auth` kritikus sebezhetőségének javítása (`npm audit --omit=dev`). Nézd meg a többi high szintű tételt is. Major verzióváltásnál olvasd el a changelogot, és csak azt frissítsd, ami nem tör el. Utána: tsc, lint, tesztek, és ha lehet, build.
2. Halott kód törlése: a NYERS-ADATOK.md 2. pontjában lévő fájlok. Törlés előtt mindegyikre keress rá újra (dinamikus `import()`, sztringben hivatkozott útvonal, barrel export). Ha bármelyiket mégis használja valami, hagyd meg, és írd le, miért. Utána takarítsd ki a `npx tsx scripts/check-i18n.ts` által listázott, nem használt i18n kulcsokat a hu.json-ból és az en.json-ból.
3. Tesztek szétválasztása: a tests/unit/config-registry.test.ts és a tests/unit/migrations/schema-consistency.test.ts remote D1-et kérdez. Tedd őket egy külön `test:integration` scriptbe, hogy a sima `npm test` hitelesítés nélkül is zöld legyen. Igazítsd a .github/workflows/deploy.yml-t, hogy az integrációs tesztek ott is fussanak, ahol eddig.
4. README javítása: a hitelesítés Better Auth, nem Cloudflare Access (lásd middleware.ts és CLAUDE.md). Javítsd az ellentmondó részeket.

## Mit keress és ellenőrizz munka közben

- A halott-kód listán szereplő fájlok tényleg sehol nincsenek használva.
- A frissítés után nem tört el semmi a hitelesítésnél: a middleware.ts és a lib/auth/* a better-auth API-ját használja, ezt különösen nézd át.
- A `lib/db/repositories/orders.ts` 76. sorában egy valódi NUL bájt van egy sztringben, ezért a grep binárisnak látja: `grep -a`-val keress benne. Ne javítsd ebben a fázisban, csak tudj róla.
- Ha az auditban valamit tévesnek találsz, ne kerüld meg: írd le, mit láttál és miért.

## Amit NE csinálj

- Ne kezdd el a 2–4. fázist (árazási tesztek, config-összevonás, duplikációk összevonása). Azok külön feladatok.
- Ne bonts fájlokat pusztán a sorszám miatt, és ne módosítsd a Benolam CLAUDE.md-jét (a 200 soros szabályról a tulajdonos dönt).
- Ne nyúlj az élő lead webhookhoz és a már lefuttatott migrációkhoz.
- Ne pusholj a `main` ágra. Dolgozz külön ágon, és PR-t csak akkor nyiss, ha kérik.

## A végén ezt add le

- Ágat és commitokat, lépésenként egy-egy mondattal.
- A tsc, lint, teszt és build eredményét: mi futott, mi ment át, mi nem és miért.
- Az `npm audit` állapotát előtte és utána.
- Mit nem csináltál meg vagy hagytál meg szándékosan, és miért.
- Ha az audit valamelyik állítása nem stimmelt, azt külön.
```
