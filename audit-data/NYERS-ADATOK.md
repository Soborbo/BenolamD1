# Benolám audit — nyers adatok (Soborbo/Benolam @ 36f2f83, 2026-12-03)

Minden lista az alábbi parancsokkal reprodukálható a Benolam repó gyökeréből.

## 1. 200 sor fölötti forrásfájlok
`find app components lib config workers types middleware.ts -name "*.ts*" | xargs wc -l | awk '$1>200'`
```
    683 lib/db/repositories/orders.ts
    653 components/orders/OrderForm.tsx
    493 app/[locale]/(dashboard)/leads/page.tsx
    481 components/dashboard/OrderKanban.tsx
    472 app/[locale]/(dashboard)/users/page.tsx
    467 components/inventory/NewShipmentForm.tsx
    459 components/orders/product-forms/TrapezlemezForm.tsx
    458 components/orders/product-forms/KeriteslecForm.tsx
    453 lib/db/repositories/customers.ts
    453 components/orders/OrderEditForm.tsx
    452 components/orders/product-forms/KontenerForm.tsx
    446 app/[locale]/(dashboard)/logs/page.tsx
    438 components/delivery/RouteMap.tsx
    435 types/index.ts
    419 components/orders/KanbanBoard.tsx
    404 components/inventory/InventoryOverview.tsx
    403 app/[locale]/(dashboard)/submissions/page.tsx
    400 components/orders/CustomerSearch.tsx
    399 lib/email-templates.ts
    396 components/callbacks/CallbackList.tsx
    390 components/reports/SalesHeatMap.tsx
    387 components/delivery/DeliveryBoard.tsx
    362 lib/db/repositories/call-logs.ts
    361 components/performance/KPICharts.tsx
    350 components/orders/OrderSummary.tsx
    328 components/export/ExportForm.tsx
    328 app/[locale]/(dashboard)/performance/page.tsx
    321 components/customers/CustomerMergeModal.tsx
    312 components/performance/UserPerformanceTable.tsx
    302 lib/api/server/user-performance.ts
    299 components/orders/OrderDetail.tsx
    298 components/production/ProductionList.tsx
    291 components/submissions/SubmissionsList.tsx
    290 app/[locale]/(dashboard)/prices/page.tsx
    282 components/orders/OrderList.tsx
    280 components/performance/SalesStatistics.tsx
    264 app/[locale]/(dashboard)/sites/page.tsx
    260 components/orders/ProductDataDisplay.tsx
    257 components/callbacks/CallbackReminder.tsx
    252 components/layout/mobile-sidebar.tsx
    239 app/[locale]/(dashboard)/customers/[id]/page.tsx
    235 app/[locale]/(dashboard)/orders/[id]/page.tsx
    233 components/search/GlobalSearch.tsx
    227 components/performance/SourcePerformanceChart.tsx
    227 app/[locale]/(dashboard)/users/UserModal.tsx
    222 components/orders/BulkActionBar.tsx
    221 components/layout/SessionManager.tsx
    217 lib/db/repositories/sites.ts
    216 lib/validations.ts
    211 app/api/webhooks/lead/route.ts
    208 components/customers/CustomerForm.tsx
    207 components/layout/sidebar.tsx
    204 lib/lead-source.ts
    201 components/orders/OrderSearch.tsx
```

## 2. Halott kód (sehonnan nem importált fájlok)
Ellenőrzés: import-keresés az app, components, lib, workers, middleware.ts, scripts, tests mappákban. A KanbanBoard.tsx-et csak a halott KanbanDashboard.tsx importálja.
```
  140 lib/hooks/useOptimisticUpdate.ts
   73 lib/external-sites.ts
   80 lib/auth/access.ts
  106 lib/theme-config.ts
   49 lib/logger.ts
  399 lib/email-templates.ts
   49 lib/email.ts
   19 components/ui/skeleton.tsx
  291 components/submissions/SubmissionsList.tsx
  158 components/delivery/DeliveryList.tsx
  153 components/orders/LeadSourceSelect.tsx
  299 components/orders/OrderDetail.tsx
   68 components/orders/DeliveryOption.tsx
   44 components/orders/WebOrderButton.tsx
   99 components/orders/KanbanDashboard.tsx
  419 components/orders/KanbanBoard.tsx
  170 components/search/SidebarSearch.tsx
  162 components/performance/ComparisonCards.tsx
  227 components/performance/SourcePerformanceChart.tsx
   29 components/layout/header.tsx
   42 components/errors/ErrorBoundary.tsx
 3076 total
```

## 3. Duplikáció
`python3 audit-data/dup.py <benolam-repo-útvonal>` (8 soros normalizált ablakok)
```
significant lines 18336, duplicated (>= 8-line windows) 1441 = 7.9%
77 components/layout/mobile-sidebar.tsx <-> components/layout/sidebar.tsx
70 app/api/postcode/[code]/route.ts <-> lib/postcode-lookup.ts
47 app/[locale]/(dashboard)/leads/page.tsx <-> app/[locale]/(dashboard)/submissions/page.tsx
26 components/orders/product-forms/KeriteslecForm.tsx <-> components/orders/product-forms/TrapezlemezForm.tsx
16 components/performance/UserPerformanceTable.tsx <-> lib/api/server/user-performance.ts
7 app/[locale]/(dashboard)/call-log/page.tsx <-> app/[locale]/(dashboard)/callbacks/page.tsx
7 components/orders/OrderDetail.tsx <-> components/orders/OrderList.tsx
5 app/[locale]/(dashboard)/customers/page.tsx <-> app/[locale]/(dashboard)/orders/page.tsx
5 app/api/heatmap/route.ts <-> components/reports/SalesHeatMap.tsx
4 app/[locale]/(auth)/forgot-password/page.tsx <-> app/[locale]/(auth)/login/page.tsx
4 app/[locale]/(dashboard)/prices/page.tsx <-> app/[locale]/(dashboard)/submissions/page.tsx
4 app/[locale]/(dashboard)/customers/[id]/page.tsx <-> app/[locale]/(dashboard)/delivered/page.tsx
4 app/api/export/orders/route.ts <-> components/search/GlobalSearchResults.tsx
4 components/orders/product-forms/KontenerForm.tsx <-> components/orders/product-forms/MosdoKontenerForm.tsx
3 app/[locale]/(dashboard)/customers/page.tsx <-> app/[locale]/(dashboard)/page.tsx
-- intra-file top
123 app/[locale]/(dashboard)/submissions/page.tsx
110 app/[locale]/(dashboard)/leads/page.tsx
91 components/layout/sidebar.tsx
91 components/layout/mobile-sidebar.tsx
77 app/api/postcode/[code]/route.ts
77 lib/postcode-lookup.ts
61 components/orders/product-forms/KeriteslecForm.tsx
61 components/orders/product-forms/TrapezlemezForm.tsx
49 components/orders/OrderDetail.tsx
48 components/dashboard/OrderKanban.tsx
```

## 4. Lokálisan újradefiniált státusz-térképek
`grep -rlE "(erdeklodo|megrendelve)\s*:" app components`
```
app/[locale]/(dashboard)/submissions/page.tsx
app/[locale]/(dashboard)/leads/page.tsx
app/api/export/orders/route.ts
components/orders/OrderDetail.tsx
components/orders/KanbanBoard.tsx
components/orders/OrderSearch.tsx
components/orders/StatusProgressBar.tsx
components/orders/StatusBadge.tsx
components/search/GlobalSearchResults.tsx
components/dashboard/OrderKanban.tsx
```

## 5. Közvetlen szerepkör-vizsgálatok (role === ...)
```
app/[locale]/(dashboard)/users/page.tsx:93:    if (userToDelete?.role === "superadmin") {
app/[locale]/(dashboard)/users/page.tsx:402:                          user.role === "superadmin"
app/[locale]/(dashboard)/users/page.tsx:404:                            : user.role === "admin"
app/[locale]/(dashboard)/users/page.tsx:444:                          disabled={user.id === currentUser?.id || user.role === "superadmin"}
app/[locale]/(dashboard)/users/UserModal.tsx:59:    if (formData.role === "superadmin" && user?.role !== "superadmin") {
app/[locale]/(dashboard)/users/UserModal.tsx:76:      if (formData.role === "driver" && formData.team) {
app/[locale]/(dashboard)/users/UserModal.tsx:171:              disabled={user?.role === "superadmin"}
app/[locale]/(dashboard)/users/UserModal.tsx:177:              {user?.role === "superadmin" && <option value="superadmin">Superadmin</option>}
app/[locale]/(dashboard)/users/UserModal.tsx:179:            {user?.role === "superadmin" && (
app/[locale]/(dashboard)/users/UserModal.tsx:187:          {formData.role === "driver" && (
app/[locale]/(dashboard)/submissions/page.tsx:71:      const hasRole = currentUser.role === "superadmin" || currentUser.role === "admin";
app/[locale]/(dashboard)/delivery/page.tsx:31:        currentUser.role === "driver" ? (currentUser.team ?? undefined) : undefined;
app/[locale]/(dashboard)/leads/page.tsx:86:      const hasRole = currentUser.role === "superadmin" || currentUser.role === "admin";
app/[locale]/(dashboard)/delivered/page.tsx:30:      const daysBack = role === "superadmin" ? undefined : 7;
app/[locale]/(dashboard)/inventory/page.tsx:24:      const hasRole = currentUser.role === "superadmin" || currentUser.role === "admin";
app/[locale]/(dashboard)/prices/page.tsx:72:      const hasRole = currentUser.role === "superadmin" || currentUser.role === "admin";
app/api/users/route.ts:42:    if (role === "superadmin") {
app/api/users/[id]/route.ts:35:    if (existing.role === "superadmin" && body.role && body.role !== "superadmin") {
app/api/users/[id]/route.ts:38:    if (body.role === "superadmin" && existing.role !== "superadmin") {
app/api/users/[id]/route.ts:67:    if (target.role === "superadmin") throw clientError("Cannot delete superadmin account", 400);
app/api/orders/delivery/route.ts:22:      user.role === "driver"
app/api/logs/route.ts:50:      user.role === "superadmin"
lib/auth/permissions.ts:84:  if (user.role === "superadmin") return true;
lib/auth/permissions.ts:88:    if (user.role === "production") return ctx.order.status === "megrendelve";
lib/auth/permissions.ts:89:    if (user.role === "driver") {
lib/auth/permissions.ts:146:  if (user.role === "driver" && user.team == null) {
lib/auth/permissions.ts:152:  if (user.role === "superadmin" || user.role === "admin") return;
lib/db/repositories/users.ts:57:  const team = input.role === "driver" ? (input.team ?? null) : null;
lib/db/repositories/users.ts:90:    binds.push(fields.role, fields.role === "driver" ? (fields.team ?? null) : null);
lib/db/repositories/orders.ts:71:  if (user.role === "production") {
lib/db/repositories/orders.ts:73:  } else if (user.role === "driver") {
lib/db/repositories/orders.ts:131:  if (user.role === "production") {
lib/db/repositories/orders.ts:133:  } else if (user.role === "driver") {
```

## 6. Fájlok, amelyek a modularis_kontener slugot említik (új termék költsége)
```
app/[locale]/(dashboard)/submissions/page.tsx
app/[locale]/(dashboard)/leads/page.tsx
app/[locale]/(dashboard)/delivered/page.tsx
app/api/orders/by-product/route.ts
app/api/export/orders/route.ts
components/submissions/SubmissionsList.tsx
components/orders/ProductDataDisplay.tsx
components/orders/KanbanBoard.tsx
components/orders/PriceSummaryPanel.tsx
components/orders/OrderEditForm.tsx
components/orders/OrderSummary.tsx
components/orders/order-total.ts
components/orders/OrderSearch.tsx
components/orders/OrderForm.tsx
components/orders/OrderList.tsx
components/orders/ProductTabs.tsx
components/orders/KanbanDashboard.tsx
components/export/ExportForm.tsx
components/customers/CustomerList.tsx
components/search/GlobalSearchResults.tsx
components/dashboard/OrderKanban.tsx
lib/external-sites.ts
lib/validations.ts
lib/api/server/orders-stats.ts
lib/email-templates.ts
lib/lead-source.ts
lib/pricing/contact.ts
types/index.ts
```

## 7. Kódba írt magyar UI-szöveg (fájlonként, sorok száma)
`grep -rnP "[áéíóöőúüű...]" --include=*.tsx`, komment-sorok nélkül
```
     55 components/orders/ProductDataDisplay.tsx
     30 app/[locale]/(dashboard)/prices/page.tsx
     16 components/orders/PriceSummaryPanel.tsx
     16 components/orders/LeadSourceSelect.tsx
     15 components/orders/OrderList.tsx
     14 components/orders/BulkActionBar.tsx
     14 app/[locale]/(dashboard)/users/UserModal.tsx
     12 components/production/ProductionList.tsx
     12 components/orders/product-forms/KontenerForm.tsx
     12 components/orders/OrderSearch.tsx
     12 components/customers/CustomerForm.tsx
     12 app/[locale]/(auth)/set-password/page.tsx
     11 components/search/GlobalSearchResults.tsx
     10 components/orders/OrderEditForm.tsx
     10 app/[locale]/(dashboard)/submissions/page.tsx
      7 components/ui/KompaasCallButton.tsx
      7 app/[locale]/(auth)/login/page.tsx
      7 app/[locale]/(auth)/forgot-password/page.tsx
      6 components/orders/product-forms/KeriteslecForm.tsx
      6 components/orders/StatusProgressBar.tsx
      6 app/[locale]/(dashboard)/performance/page.tsx
      6 app/[locale]/(dashboard)/orders/[id]/page.tsx
      5 components/orders/product-forms/TrapezlemezForm.tsx
      5 components/customers/CustomerList.tsx
      4 components/ui/inline-calendar.tsx
      4 components/orders/ProductTabs.tsx
      4 components/orders/DeliveryOption.tsx
      4 components/layout/SessionManager.tsx
      4 components/customers/CustomerMergeModal.tsx
      4 app/[locale]/(dashboard)/layout.tsx
      4 app/[locale]/(dashboard)/callbacks/page.tsx
      3 components/search/GlobalSearch.tsx
      3 components/performance/SalesStatistics.tsx
      3 components/orders/WebOrderButton.tsx
      3 components/orders/OrderForm.tsx
      3 components/inventory/NewShipmentForm.tsx
      3 components/inventory/InventoryOverview.tsx
      3 app/[locale]/(dashboard)/sites/page.tsx
      3 app/[locale]/(dashboard)/orders/new/page.tsx
      3 app/[locale]/(dashboard)/orders/[id]/edit/page.tsx
      3 app/[locale]/(dashboard)/not-found.tsx
      3 app/[locale]/(dashboard)/customers/[id]/page.tsx
      2 components/search/SidebarSearch.tsx
      2 components/orders/KanbanDashboard.tsx
      2 components/delivery/RouteMap.tsx
      2 app/[locale]/(dashboard)/production/page.tsx
      2 app/[locale]/(dashboard)/logs/page.tsx
      2 app/[locale]/(dashboard)/error.tsx
      1 components/ui/password-input.tsx
      1 components/performance/UserPerformanceTable.tsx
      1 components/orders/KanbanBoard.tsx
      1 components/layout/language-switcher.tsx
      1 components/layout/floating-action-button.tsx
      1 components/layout/ThemeToggle.tsx
      1 components/dashboard/OrderKanban.tsx
      1 app/[locale]/layout.tsx
      1 app/[locale]/(dashboard)/reports/geography/page.tsx
      1 app/[locale]/(dashboard)/customers/new/page.tsx
      1 app/[locale]/(dashboard)/call-log/page.tsx
```

## 8. Nyers fetch a lib/api/client helyett
```
components/ui/KompaasCallButton.tsx
components/export/ExportForm.tsx
components/performance/UserPerformanceTable.tsx
components/performance/SourcePerformanceChart.tsx
components/layout/floating-action-button.tsx
components/reports/SalesHeatMap.tsx
app/[locale]/(dashboard)/permissions/page.tsx
app/[locale]/(dashboard)/users/page.tsx
app/[locale]/(dashboard)/users/UserModal.tsx
app/[locale]/(dashboard)/logs/page.tsx
```

## 9. NUL bájt
`lib/db/repositories/orders.ts:76` — `binds.push(user.team ?? "\\0__no_team__")` valódi 0x00 bájttal.

## 10. Ellenőrző parancsok kimenete (összefoglaló)
```
tsc --noEmit: 0 hiba
eslint .: 0 hiba, 0 warning
 FAIL  tests/unit/config-registry.test.ts > registry <-> D1 parity (benolam-dev)
 FAIL  tests/unit/migrations/schema-consistency.test.ts [ tests/unit/migrations/schema-consistency.test.ts ]
 Test Files  2 failed | 13 passed (15)
      Tests  92 passed | 10 skipped (102)
npm audit --omit=dev:
@vitest/mocker  <=4.1.11
Severity: moderate
baseline-browser-mapping  >=2.0.0 <2.11.0
Severity: moderate
better-auth  1.1.3 - 1.7.6
Severity: critical
nanoid  <=3.3.17
Severity: high
next  9.3.4-canary.0 - 16.4.4
Severity: critical
postcss  <=8.5.22
Severity: high
sharp  <=0.35.5-rc.1
Severity: high
source-map-js  1.0.0 - 1.2.1
Severity: high
vite  8.0.0 - 8.1.5
Severity: high
xlsx  *
Severity: high
zod  <4.6.6
Severity: high
```
