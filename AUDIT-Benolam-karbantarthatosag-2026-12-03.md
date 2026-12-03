# Benolám CRM — karbantarthatósági és architektúra audit

**Dátum:** 2026-12-03
**Vizsgált repó:** `Soborbo/Benolam` (`main`, utolsó commit: 2026-08-14, `36f2f83`)
**Megjegyzés:** a `Soborbo/BenolamD1` repó üres (csak egy 1 soros README van benne), ezért a tényleges rendszert, a `Benolam` repót auditáltam.
**Fókusz:** fejleszthetőség, terjengősség és bőbeszédűség, kódméret, a modulok elkülönítése. (A biztonsági szempontokat a repóban lévő `CODE-AUDIT-2026-06-10.md` és `SECURITY-AUDIT.md` már lefedi; ide csak a változásokat vettem fel.)

---

## 1. Összefoglaló

| Szempont | Értékelés | Röviden |
|---|---|---|
| Rétegzés (API → repository → D1) | **Jó (8/10)** | Nincs nyers SQL a route-okban (kivétel a `/api/health`), a jogosultság központi és alapértelmezésben tiltó. |
| Típusbiztonság, statikus ellenőrzés | **Nagyon jó (9/10)** | A `tsc` strict módban hibátlan, az ESLint 0 hibával fut, nincs `any`, nincs `@ts-ignore`, nincs `eslint-disable`. |
| Fájlméret, terjengősség | **Közepes (5/10)** | A saját „max. 200 sor/fájl” szabályt 54 fájl (21%) sérti, kettő 600 sor fölött van. A logika a UI-ban él. |
| Duplikáció, halott kód | **Gyenge–közepes (4/10)** | Kb. 8% duplikált kódblokk és kb. 3000 sor halott kód (kb. 8,5%). |
| Doménkonfiguráció egy helyen | **Közepes (5/10)** | Van `config/` registry, de a státusz- és termékszín-térképek 10 fájlban újra definiáltak. Egy új termék kb. 28 fájlt érint. |
| Tesztek | **Gyenge (4/10)** | 1300 sor teszt a 35 600 sor kódra (kb. 3,7%). Csak a lib/backend van lefedve; UI-, API-route- és árazási teszt nincs. |
| Dokumentáció | **Bőséges, de elcsúszott (5/10)** | 27 aktív `.md` fájl kb. 7400 sorral; a README még a régi Cloudflare Access hitelesítést írja le. |
| Függőségek | **Sürgős** | Az `npm audit` **critical** szintű hibát jelez a `next` és a `better-auth` csomagnál is. |

**Összkép:** az alapok szilárdak. Tiszta a backend-rétegzés, szigorú a tipizálás, és működik a minőségkapu a CI-ban. A fejlesztést nem az architektúra lassítja, hanem a **frontend**: túl nagy, „mindent egyben” kliens-komponensek, sok másolt kód és halott fájl. Egy új funkció vagy termék hozzáadása ma közepesen nehéz, és könnyű közben hibázni. Kb. 2–3 hét célzott refaktorral ez jól kezelhetővé tehető.

---

## 2. Méretek (kódsorok)

### 2.1 Teljes kép (a `node_modules`, a `package-lock.json` és az `archive/` nélkül)

| Típus | Fájlok | Sorok |
|---|---:|---:|
| `.tsx` (React) | 113 | 21 348 |
| `.ts` | 170 | 14 229 |
| **TS/TSX összesen** | **283** | **35 577** |
| `.sql` (migrációk és ad-hoc SQL) | 19 | 1 687 |
| `.mjs` (scriptek) | 8 | 567 |
| `.json` (i18n, konfig) | 6 | 2 044 |
| `.md` (dokumentáció) | 27 | 7 351 |
| `archive/` (Supabase-maradvány, nem használt) | 19 | 7 372 |

### 2.2 Megoszlás rétegenként (TS/TSX)

| Réteg | Sorok | Arány |
|---|---:|---:|
| `components/` | 15 841 | 45% |
| `app/` (oldalak és API) | 8 685 | 24% |
| `lib/` (üzleti logika, DB, auth) | 8 159 | 23% |
| `tests/` | 1 301 | 3,7% |
| `scripts/` | 663 | 2% |
| `types/` | 537 | 1,5% |
| `workers/` | 329 | 1% |
| `config/` | 278 | 0,8% |

**Következtetés:** a kód közel fele UI-komponens, és a 113 TSX fájlból 101 `"use client"`. A rendszer gyakorlatilag kliensoldali SPA a Next.js App Routeren belül; a Server Components előnyeit (kevesebb kliens-JS, szerveren futó adatbetöltés) alig használja ki.

### 2.3 Fájlméret-eloszlás (260 forrásfájl)

| Méret | Fájlok |
|---|---:|
| ≤ 100 sor | 147 |
| 101–200 sor | 59 |
| 201–300 sor | 24 |
| 301–500 sor | 28 |
| > 500 sor | 2 |

**A 15 legnagyobb fájl:**

| Sor | Fájl |
|---:|---|
| 683 | `lib/db/repositories/orders.ts` (32 exportált függvény) |
| 653 | `components/orders/OrderForm.tsx` (14 `useState`) |
| 493 | `app/[locale]/(dashboard)/leads/page.tsx` |
| 481 | `components/dashboard/OrderKanban.tsx` |
| 472 | `app/[locale]/(dashboard)/users/page.tsx` |
| 467 | `components/inventory/NewShipmentForm.tsx` |
| 459 | `components/orders/product-forms/TrapezlemezForm.tsx` |
| 458 | `components/orders/product-forms/KeriteslecForm.tsx` |
| 453 | `lib/db/repositories/customers.ts` |
| 453 | `components/orders/OrderEditForm.tsx` |
| 452 | `components/orders/product-forms/KontenerForm.tsx` |
| 446 | `app/[locale]/(dashboard)/logs/page.tsx` |
| 438 | `components/delivery/RouteMap.tsx` |
| 435 | `types/index.ts` |
| 419 | `components/orders/KanbanBoard.tsx` (**halott kód**, lásd 4.2) |

---

## 3. Erősségek

1. **Tiszta backend-rétegzés.** Az API route-ok vékonyak. A sorrend mindenhol ugyanaz: `requireUser()` → `assertPermission()` → Zod `parseBody()` → repository-hívás → mapper → `errorResponse()`. A 44 route közül csak a `/api/health` ír saját SQL-t. A repository-k (`lib/db/repositories/*`, 14 fájl) egy helyre gyűjtik a D1-elérést.
2. **Alapértelmezésben tiltó jogosultságkezelés.** A `lib/auth/permissions.ts`-ben egy `Action → szerepek` térkép van, a sorszintű szabályok (production, driver) külön kezelve. A tesztek lefedik (`tests/unit/auth/permissions.test.ts`).
3. **Auditált mutációk.** Az `AuditMeta` a repository-ba jut be, így a naplózást nem lehet elfelejteni.
4. **Szigorú statikus ellenőrzés.** Strict TS, `no-explicit-any: error`, `no-console` és `no-empty` szabály az alkalmazáskódban. Az egész kódbázisban mindössze 3 `as unknown as` cast van, `@ts-ignore` és `eslint-disable` egy sincs.
5. **Van egységes konfigurációs forrás:** `config/products`, `config/sites`, `config/statuses.ts`, `config/roles.ts`. Egy teszt ellenőrzi, hogy a registry egyezik-e a D1 tartalmával.
6. **A CI minőségkapu:** a deploy előtt lefut a lint, a teszt, a security-teszt és az i18n-ellenőrzés.
7. **Jó szándékú dokumentáció:** van például `docs/extending-with-new-product.md`, és a kódkommentek megmagyarázzák, *miért* készült úgy valami (pl. a `middleware.ts` Cloudflare Access → Better Auth váltása).

---

## 4. Problémák és megállapítások

### 4.1 Méret- és felelősségsértések (terjengősség)

- **54 fájl (21%) sérti a saját 200 soros szabályt.** A korábbi audit 29-et jelzett, és az `OrderForm`-ot, valamint az `orders.ts` repót nevezte meg következő lépésként. Ez nem történt meg.
- **A „god component” minta:** az `OrderForm.tsx` (14 `useState`), a `NewShipmentForm.tsx` (12), a `users/page.tsx` (12) és a `logs/page.tsx` (11) egy fájlban kezeli az adatbetöltést, az állapotot, az üzleti számítást és a megjelenítést. Az oldalszintű `page.tsx` fájlok kliens-komponensek, és saját maguk hívnak `fetch`-et.
- **Az árazási logika a UI-ban él.** A `TrapezlemezForm.tsx` például maga számolja a négyzetmétert (`TRAPEZ_SZAMLAZOTT_SZELESSEG = 1.16`), a csavarszükségletet és az ingyenes szállítás küszöbét. Ez üzleti szabály, a `lib/pricing/*`-ban lenne a helye, ahol tesztelni is lehetne. Most egyetlen árazási teszt sincs.
- **Az `orders.ts` repository 683 sor és 32 export:** listázás, statisztika, heatmap, export, dashboard és keresés egy fájlban. Természetes bontás: `orders/crud.ts`, `orders/queries.ts`, `orders/reports.ts`.
- **A `types/index.ts` 435 sor:** egyetlen típusgyűjtő, ami mindent importál. Jobb lenne doménenként szétosztani.

### 4.2 Halott kód (kb. 3000 sor, a forráskód kb. 8,5%-a)

Ezeket a fájlokat **sehonnan nem importálja semmi**: sem az `app`, sem a `components`, sem a `lib`, `workers`, `tests` vagy `scripts` mappa.

| Fájl | Megjegyzés |
|---|---|
| `components/orders/KanbanDashboard.tsx` és az általa használt `KanbanBoard.tsx` (419 sor) | párhuzamos Kanban; az élő változat a `components/dashboard/OrderKanban.tsx` |
| `components/orders/OrderDetail.tsx`, `DeliveryOption.tsx`, `LeadSourceSelect.tsx`, `WebOrderButton.tsx` | |
| `components/delivery/DeliveryList.tsx`, `components/submissions/SubmissionsList.tsx` | |
| `components/search/SidebarSearch.tsx`, `components/layout/header.tsx` | |
| `components/performance/ComparisonCards.tsx`, `SourcePerformanceChart.tsx` | |
| `components/errors/ErrorBoundary.tsx`, `components/ui/skeleton.tsx` | |
| `lib/email.ts`, `lib/email-templates.ts` (399 sor) | az e-mail küldést már a `workers/email-sender.ts` végzi |
| `lib/auth/access.ts` | a régi Cloudflare Access JWT-ellenőrzés maradványa |
| `lib/logger.ts`, `lib/theme-config.ts`, `lib/external-sites.ts`, `lib/hooks/useOptimisticUpdate.ts` | |

Ezen felül kb. **94 nem használt i18n kulcs** van (a `test:i18n` maga listázza őket), a repóban pedig ott van a 7400 soros `archive/` mappa és a `spec/` mappa is.

**Hatás:** aki a kódban keres, kétszer annyi találatot kap, és könnyen a halott változatot módosítja (pl. két Kanban, két rendelés-részletező).

### 4.3 Duplikáció (kb. 8%)

Saját mérés: azonos, legalább 8 soros, nem triviális kódblokkokat kerestem. 18 336 érdemi sorból 1441 (7,9%) duplikált. A legnagyobb párok:

| Ismétlődő ablakok | Fájlpár | Javaslat |
|---:|---|---|
| 77 | `layout/sidebar.tsx` ↔ `layout/mobile-sidebar.tsx` | közös `NavItems` konfiguráció és komponens |
| 70 | `api/postcode/[code]/route.ts` ↔ `lib/postcode-lookup.ts` | ugyanaz a statikus irányítószám-térkép kétszer, miközben a KV-ben is megvan |
| 47 | `leads/page.tsx` ↔ `submissions/page.tsx` | közös `LeadList` komponens szűrő-propokkal |
| 26 | `KeriteslecForm.tsx` ↔ `TrapezlemezForm.tsx` | közös méretsor-kalkulátor és szállítási blokk |
| 16 | `UserPerformanceTable.tsx` ↔ `lib/api/server/user-performance.ts` | a kliens újraszámolja, amit a szerver már kiszámolt |

**Szétszórt doménkonstansok:** saját `STATUS_CONFIG` vagy színtérkép van **10 fájlban** (`leads`, `submissions`, `StatusBadge`, `StatusProgressBar`, `OrderKanban`, `KanbanBoard`, `OrderSearch`, `GlobalSearchResults`, `OrderDetail`, `export/orders`). A `config/statuses.ts` csak a sorrendet és az átmeneteket tartalmazza, a megjelenítést nem. Hasonlóan: 29 helyen van közvetlen `role === "..."` vizsgálat a központi `can()` vagy `hasRole()` helyett.

### 4.4 Modulhatárok

| Határ | Állapot |
|---|---|
| `app/api` → `lib/db/repositories` | ✅ tiszta |
| `components` → `lib/api/client` (típusos fetch wrapper) | 🔶 részben: 10 komponens és oldal még nyers `fetch`-et használ (pl. `users/page.tsx`, `logs/page.tsx`, `ExportForm`, `SalesHeatMap`) |
| `components` → `lib/pricing` | 🔶 a számítás egy része a komponensben marad (lásd 4.1) |
| Jogosultság | ⚠️ **két párhuzamos rendszer:** `lib/auth/permissions.ts` (API-szintű `Action`) és `lib/permissions.ts` + `config/role-permissions.json` + KV-felülírás (navigációs oldalak). Ha a felületen engedélyeznek egy oldalt, de az API-action nem engedi, csendes 403-ak jönnek, és fordítva. Kell egy közös forrás vagy legalább egy egyezést ellenőrző teszt. |
| `lib/` gyökér | 🔶 19 laza fájl (`email.ts`, `hmac.ts`, `counters.ts`, `lead-source.ts`, `pricing-config.ts` barrel…), doménmappák nélkül. Javasolt bontás: `lib/leads/`, `lib/integrations/`, `lib/notifications/`. |
| Hibakezelés | 🔶 ad-hoc `new Error() as Error & { status }` minta; egy `HttpError` osztály vagy egy `badRequest()` helper tisztább lenne. |
| Kódolási furcsaság | `lib/db/repositories/orders.ts:76` egy **NUL bájtot** tartalmaz egy sztringliterálban (`"\0__no_team__"` valódi bájtként). A `grep` és a `file` emiatt binárisnak látja a fájlt. Ugyanez `"\u0000__no_team__"` escape-pel olvasható maradna. |

### 4.5 Új termék hozzáadásának költsége (a fejleszthetőség próbája)

A `docs/extending-with-new-product.md` hét lépést ír le. A valóságban a `modularis_kontener` slug **28 fájlban** szerepel (típusok, színtérképek, űrlap-switch, export, heatmap, i18n). A `Record<ProductType, …>` típusok szerencsére fordítási hibával jelzik a legtöbb kihagyott helyet, ami sokat segít. Az `OrderForm` viszont még kézi switch-csel választja ki a termékűrlapot; a dokumentáció is „follow-up”-ként említi. **Becslés: egy új termék ma 1,5–3 nap, a registry-alapú bővítés után fél–1 nap lehetne.**

### 4.6 Bőbeszédűség és dokumentáció

- **27 aktív `.md` fájl** (kb. 7400 sor), ebből 9 a repó gyökerében: `CLAUDE.md`, `CLAUDE_CODE_MASTER.md`, `MIGRATION-PROGRESS.md`, `CODE-AUDIT-…`, `SECURITY-AUDIT.md`, `BUNDLE_OPTIMIZATION.md`, `DEPLOYMENT_CHECKLIST.md`, `SETUP.md`, `README.md`. Ehhez jön a `spec/` mappa két `CLAUDE-RULES.md` fájllal. Ez sok átfedő „igazságforrás”.
- **Elcsúszás:** a `README.md` szerint a hitelesítés **Cloudflare Access**, „nincs jelszó”. A `CLAUDE.md` és a `middleware.ts` szerint 2026-05-23 óta **Better Auth** van. A korábbi audit szerint a hardcoded UI-szövegek ki vannak javítva, mégis **63 TSX fájlban kb. 390 sor ékezetes magyar szöveg** van közvetlenül a JSX-ben (pl. `PriceSummaryPanel.tsx`: „Árajánlat”, „Összesen”; `KeriteslecForm.tsx`: „Sűrűség…”). Ez az angol nyelvű felületet is töri.
- A kódkommentek bőbeszédűek, de hasznosak (a *miért*-et írják le), ez inkább erény. Néhol a magyar és az angol vegyesen szerepel az azonosítókban (`lemezek`, `hossz`, `darab`, `szin`, `csavar` mellett `onChange`, `data`). Ez a doménhez illeszkedik, de nehezíti a nem magyar fejlesztők bevonását.

### 4.7 Tesztek

- **15 tesztfájl és 102 teszt.** 92 sikeres, 10 kihagyott, **2 fájl elbukik** remote D1-hozzáférés nélkül (`config-registry`, `schema-consistency`; ezek `wrangler d1 execute --remote`-ot hívnak). Ezek valójában integrációs tesztek, a sima `npm test`-ből ki kellene választani őket (pl. `test:integration`), különben a helyi futás mindig piros.
- **Lefedett:** jogosultság, session, HMAC, idempotencia, audit, státuszátmenet, workerek.
- **Nem lefedett:** az árazás (`lib/pricing/*`, pedig ez pénzt számol), az API route-ok, a repository-lekérdezések nagy része és a teljes UI.
- A CI `build` jobja csak lintet futtat, tesztet nem; a teszt csak a deploy jobban fut.

### 4.8 Függőségek (sürgős, nem karbantarthatósági kérdés)

Az `npm audit --omit=dev` a mostani lock fájlra:

- **`next` – critical**
- **`better-auth` – critical** (1.1.3–1.7.6 tartomány)
- `nanoid`, `postcss` – high
- valamint az `xlsx` (ismert, el nem javított hibák; a korábbi audit elfogadott kockázatként dokumentálta)

A `next` és a `better-auth` frissítése a legsürgősebb teendő ebben a listában.

---

## 5. Javasolt teendők, prioritás szerint

| # | Teendő | Ráfordítás | Hatás |
|---|---|---|---|
| 1 | `next` és `better-auth` frissítése (critical hibák), build és smoke teszt | 0,5 nap | biztonság |
| 2 | Halott kód törlése (4.2 lista, kb. 3000 sor) és a nem használt i18n kulcsok takarítása | 0,5 nap | -8,5% kód, kevesebb tévút |
| 3 | A remote D1-et igénylő tesztek kiválasztása `test:integration` alá; a CI `build` jobja futtasson unit tesztet | 0,5 nap | megbízható zöld/piros jelzés |
| 4 | `config/statuses.ts` és `config/products` bővítése megjelenítési adatokkal (szín, ikon), a 10 lokális térkép kiváltása | 1 nap | egy helyen változtatható domén |
| 5 | Unit tesztek a `lib/pricing/*`-hoz; az űrlapokban maradt árazási logika (m², csavar, szállítás) átköltöztetése | 2 nap | pénzügyi hibák ellen véd |
| 6 | Az `OrderForm` bontása: registry-alapú termékűrlap-választás, `useOrderForm` hook, közös méretsor-kalkulátor komponens | 2–3 nap | új termék: fél–1 nap |
| 7 | Sidebar és mobil sidebar, leads és submissions, postcode route és lib összevonása | 1–1,5 nap | -kb. 500 sor |
| 8 | Az `orders.ts` és a `customers.ts` repository bontása (crud / queries / reports) | 1 nap | átláthatóság |
| 9 | Egyetlen jogosultsági forrás (vagy egyezést ellenőrző teszt) a `lib/permissions.ts` és a `lib/auth/permissions.ts` között | 1 nap | nincs csendes 403 |
| 10 | Maradék nyers `fetch`-ek átvitele a `lib/api/client`-be; `HttpError` helper | 1 nap | egységes hibakezelés |
| 11 | A 390 hardcoded magyar UI-sor kiszervezése next-intl-be, vagy ha az angol felület nem cél, a `en` locale megszüntetése | 1–2 nap | vagy működő i18n, vagy kevesebb teher |
| 12 | Dokumentáció konszolidálása: README frissítése (Better Auth), gyökér `.md` fájlok összevonása `docs/`-ba, a lezárult audit- és migrációs naplók archiválása | 0,5 nap | egy igazságforrás |

**Összesen kb. 12–15 fejlesztői nap.** Ezután a kódbázis kb. 30 000 sor körül lenne (a mostani kb. 35 600 helyett), a 200 sor fölötti fájlok aránya 10% alá csökkenne, és egy új termék vagy új státusz bevezetése jól körülhatárolt, néhány fájlos munka lenne.

---

## 6. Módszertan

- Klón: `Soborbo/Benolam`, `main` @ `36f2f83` (shallow), `npm ci`.
- A számok mögötti teljes listák és a duplikáció-mérő script: `audit-data/NYERS-ADATOK.md`, `audit-data/dup.py`.
- Lefuttatva: `tsc --noEmit` ✅, `eslint .` ✅ (0 hiba és figyelmeztetés), `vitest run` (92 ✅, 10 kihagyva, 2 fájl ❌ remote D1 hiánya miatt), `scripts/check-i18n.ts` ✅ (94 nem használt kulcs), `npm audit --omit=dev`.
- Sorszámlálás: `wc -l` mappánként és kiterjesztésenként.
- Halott kód: minden `lib/` és `components/` fájlra import-keresés az összes forrás-, teszt- és scriptmappában; a találatokat egyenként ellenőriztem.
- Duplikáció: saját script, amely normalizált, legalább 8 soros, nem triviális kódblokkok egyezését keresi (importok, kommentek és zárójelsorok nélkül).
- Az `npm run build` (OpenNext) nem futott, mert ehhez Cloudflare-környezet kell. A típusellenőrzés és a lint ezt nagyrészt lefedi.
