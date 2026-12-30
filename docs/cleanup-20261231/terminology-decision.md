# CN/RU terminology vs. site gate — decision record (2026-12-31)

**Decision: the published site gate wins; no whitelist or checker weakening.**

`tools/check_site.py` (FORBIDDEN list) rejects Latin `multi-dose`, the Chinese
standard term at index `FORBIDDEN[2]`, `cartridge` / `卡式瓶`, and approval claims.
The external product-terminology rule (`~/Summed/00_Executive-Assistant/rules/product-terminology.md`)
uses `FORBIDDEN[2]` as the Chinese multi-dose descriptor. That rule file is
owned by the lead and was **not edited** in this cleanup. We use gate-safe
equivalents on the site and ask the terminology owner to reconcile the rule
with the published gate.

## Adopted product descriptors

| Platform | CN (site) | RU (site) |
|---|---|---|
| Multtipen | 单患者使用、剂量可调节、抛弃式笔式注射器 | Шприц-ручка одноразового применения для одного пациента с регулируемой дозой |
| Simject | 单患者使用、抛弃式、多剂次自动注射器平台 | Платформа многодозового автоинжектора одноразового применения для одного пациента |
| eSyrpen | 可重复使用电子智能笔式注射器（平台） | Многоразовая электронная умная шприц-ручка / Платформа многоразовых электронных умных шприц-ручек |
| eSimDuo | 智能双腔注射笔 | умная двухкамерная шприц-ручка |

- `剂量可调节` / `多剂次` replace the blocked Chinese multi-dose token; `многодозовый`
  is the natural Russian equivalent and does not use the blocked Latin token.
- Standard descriptors are applied on product detail titles/meta/og/hero and
  shortened consistently on home, products index, and cross-cards. The generic
  answer-title phrase `一次性与可重复使用注射笔` / `Одноразовая или многоразовая шприц-ручка`
  is intentionally left as a generic category question.
- CN/RU product JSON-LD descriptions are localised to the same gate-safe wording.

## Enforcement

- `docs/geo/geo-checks.py` C09 now checks (a) no raw `Dual Chamber` (bare product
  name -> `Pen Injector`), and (b) standard elements on the six CN/RU product
  detail pages.
- Raw CN/RU grep for the blocked terms is empty (see `localized-forbidden-after.txt`).
- **Follow-up for rule owner:** sync the external terminology rule so its
  Chinese multi-dose descriptor and the site gate agree; this cleanup deliberately
  does not edit the external rule file.
