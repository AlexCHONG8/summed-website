# Summed Medtech — Website

Redesign of www.summed-medtech.com. Static HTML/CSS/vanilla JS, no build step.

**Staging:** GitHub Pages 默认域名（当前 owner 账号下的 Pages 站点；地址见 `docs/geo/dns-cutover-runbook-20261229.md`）。

> 站址口径：全站 canonical 一律 `https://www.summed-medtech.com`；Pages 默认域名只作 staging，
> 不写进页面、不写进提交资料——同一内容两个可达域面对 SEO 和 AI 抓取都是负资产（`docs/geo/icp-checks.py` T10 卡这一条）。

## Structure

- `index.html` — home
- `products/` — platform overview + 5 platform pages (Simject, eSimject, Multtipen, eSyrpen, Dual Chamber)
- `capabilities/` `about/` `news/` `contact/` — company pages
- `404.html`
- `assets/` — css/js/img
- `tools/check_site.py` — page gate (overflow/overlap/images/viewport ladder/content policy)
- `tools/gate-all.sh` — run gate over every page
- `docs/geo/` — GEO/实体/备案门禁与证据（`gate-all.sh` 一次跑 geo-checks + icp-checks + redirect-checks）

## Development

Open any page in a browser, or serve locally:

```bash
python3 -m http.server
```

Gate before committing:

```bash
bash tools/gate-all.sh
```

## Content policy

- Spec disclosure: cleared headline numbers only (Multtipen ~8 N / <10 s @ 0.75 mL; Simject EAI <0.5 s). Everything else = "tailored to your URS".
- Multtiject and unannounced programs must not appear — enforced by the checker's forbidden-term gate.
- Dual Chamber: 3-step workflow story only, no chamber internals, no dates.

## Deployment

Push to `main` → GitHub Pages builds automatically.

Production cutover to www.summed-medtech.com (DNS from wanwang) is a separate step, pending approval.
