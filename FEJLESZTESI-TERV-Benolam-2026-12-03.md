# Benolám CRM — fejlesztési terv

**Dátum:** 2026-12-03
**Alap:** [AUDIT-Benolam-karbantarthatosag-2026-12-03.md](./AUDIT-Benolam-karbantarthatosag-2026-12-03.md)
**Érintett repó:** `Soborbo/Benolam`

## Döntés: célzott javítás, nem újraírás

**Javaslat: ne írjuk újra, hanem javítsuk célzottan, kb. 3 hét alatt, négy fázisban.** Úgy hagyni sem érdemes, mert a `next` és a `better-auth` kritikus sebezhetősége miatt az első fázis mindenképp kell.

### Miért nem újraírás

- **Ami egy újraírásnál a legdrágább és legkockázatosabb, az már jó:** az adatbázis-réteg, a jogosultságkezelés, a naplózás, a webhookok és a típusok.
- **A gondok a felületen vannak, és helyben javíthatók:** nagy komponensek, másolt kód, halott fájlok. Ezek nem tervezési hibák, hanem takarítási adósság.
- **Egy újraírás 2–3 hónap lenne,** közben az élő rendszer (lead-webhookok, rendelések) párhuzamosan futna, és ugyanazokat az üzleti szabályokat (árazás, státuszok) újra le kellene írni, tesztek nélkül.
- **A célzott javítás kb. 12–15 fejlesztői nap,** lépésenként élesíthető, és bármikor megállítható.

## A terv

| Fázis | Mit | Idő | Eredmény |
|---|---|---|---|
| **1. Biztonság és takarítás** | `next` és `better-auth` frissítése; a kb. 3000 sor halott kód és a 94 nem használt fordítási kulcs törlése; az éles adatbázist igénylő két teszt különválasztása; README frissítése | 2 nap | Biztonságos, 8,5%-kal kisebb kódbázis, megbízhatóan zöld tesztek |
| **2. Védőháló** | Tesztek az árazáshoz; az űrlapokban maradt árszámítás (m², csavar, szállítás) átköltöztetése a `lib/pricing`-ba | 2–3 nap | A pénzt számoló logika tesztelt, a további átalakítás biztonságos |
| **3. Egy helyen a domén** | Státuszok és termékek megjelenítése (szín, ikon) a `config/`-ba, a 10 helyi másolat kiváltása; a két jogosultsági rendszer összekötése; termékűrlap-választás registryből | 3–4 nap | Új termék vagy státusz: fél–1 nap a mostani 1,5–3 helyett |
| **4. Nagy fájlok bontása** | Rendelés-űrlap szétszedése; a két oldalsáv, a leads és a submissions oldal, valamint a duplikált irányítószám-tábla összevonása; a rendelés- és ügyfél-adatréteg bontása; maradék nyers `fetch`-ek egységesítése | 5–6 nap | Kb. 30 000 sor, a 200 sor fölötti fájlok aránya 10% alatt |

Minden fázis külön PR-okban megy, mindegyik után lefut a build és a tesztek. A 3. és 4. fázis PR-jait a felületen kézzel is ki kell próbálni, mert UI-tesztek nincsenek.

## Nyitott döntések (a tulajdonosé)

1. **Kell-e az angol felület?** Ha igen, a kb. 390 kódba írt magyar szöveget ki kell szervezni (1–2 nap). Ha nem, az angol nyelv megszüntethető, és ez a teher eltűnik. Mivel a felhasználók magyarok, az utóbbi a javaslat.
2. **Mi legyen a `BenolamD1` repóval?** Üres, a rendszer a `Benolam` repóban él. Ha nincs vele terv, törölhető vagy archiválható; ekkor az audit és ez a terv átkerülhet a `Benolam` repóba.
