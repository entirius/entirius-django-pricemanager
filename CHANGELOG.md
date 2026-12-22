# Changelog

## Unreleased

### Security

- A price edit no longer makes a price for verified customers public. `edit_price` (the admin API, bulk edit and
  PriceFighter) set `is_only_for_verified_user` to `False` on every price it wrote, so the edited product showed its
  price to everyone. An existing price keeps its flag now. A new price, from an edit or from the baseline auto-price,
  takes the flag of the general sale channel of its channel and country; before, it was always public.

### Upgrade

- With `read_from_current` on and a sale channel only for verified customers, repair the prices edited before this
  version, or they stay public. Do it before you upgrade django-matrix to the version that reads the flag of each price
  (after 5.2.2). In `manage.py shell`, look at the prices first:

  ```python
  from django.db.models import Exists, OuterRef
  from django_pricemanager.models import CurrentPrice, SaleChannel

  verified_only = SaleChannel.objects.filter(
      channel=OuterRef("channel"),
      country=OuterRef("country"),
      customer_representation__isnull=True,
      is_only_for_verified_user=True,
  )
  public = CurrentPrice.objects.filter(
      Exists(verified_only), customer_representation__isnull=True, is_only_for_verified_user=False
  )
  print(public.count(), list(public.values_list("channel__idx", "country__iso2", "product__sku")[:20]))
  public.update(is_only_for_verified_user=True)
  ```

  Then refill the prices of matrix (`fill-read-model --prices`) and purge the cached answers. An `update` does not
  start the sync by itself.

## 4.3.2 — 2026-11-29

### Changed

- The OpenAPI examples of channel identifiers read `example-store`, a neutral name.

## 4.3.1 — 2026-11-18

- Fix the storefront price of a product that is also a bundle component: `get_current_prices` (the matrix
  read-model source) returned the component rows priced inside a bundle next to the product's own row, and the read
  model kept whichever came last, so a price change (e.g. from PriceFighter) could miss the product page. It now
  returns only the product's own rows, as the legacy price-list path did.

## 4.3.0 — 2026-10-12

- Access: the module declares its own access areas on its AppConfig and its admin views (copied from the
  entirius-django-access defaults; behaviour unchanged).
- OpenAPI: `POST channels/sync/` carries the `Channels` tag (it fell back to the default tag). Metadata only.

## 4.2.1 — 2026-09-30

- Fix `manage-pricelists` crashing (`SaleChannel.DoesNotExist`) when a channel has
  no source price list. It now skips such channels with a message and exits 0,
  also in `--celery-task` mode.
- Dev lock refresh for open advisories: sqlparse 0.6.0, djangorestframework 3.18.1,
  soupsieve 2.10.

## 4.2.0 — 2026-08-09

- Price write guard: per-source write policies (`PriceSourcePolicy`) with a
  precedence matrix and enforce modes, applied across admin edits, CSV import,
  price-list generation, and migration backfills.
- Price bounds: `PriceBoundsConfig` floors per (sku, channel, country) with
  clamp/reject outcomes surfaced in edit reports and `preview_price`.
- Baseline auto-pricing: `BaselineConfig` (markup + rounding) computes prices
  from purchase costs per channel, with tombstones and automatic recalc on
  cost changes and VAT recalculations.
- `stored_source` threaded through `edit_price`; `preview_price` predicts the
  guard/bounds save outcome without writing.
- Supplier-cost subscriber re-pointed to the `django_atlas` cost signal and
  projects primary-source costs into the dedicated `PurchaseCost` store
  (soft import — no-op when atlas is absent).
- Migrations 0025–0029 (source policies, bounds, baseline config, scope
  uniqueness, config base models).

## 4.1.0 — 2026-08-06

- Aggregated bundle pricing for ranged bundles.
- Fix the eligibility annotation.

## 4.0.1 — 2026-07-12

- Restore the `validate_access_to_price_list` re-export in `output.py`
  (a hard import of django-checkout lost in the 4.0.0 migration).

## 4.0.0 — 2026-07-10

- Initial public release: price lists, channels, current prices, and price
  history for the platform. `Currency` lives in django-regional — the
  duplicate table is gone.
- Migrations squashed into a single initial migration for the Entirius epoch.
