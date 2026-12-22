# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

from django_pricemanager.models import PriceList, SaleChannel


def get_latest_pricelist_by_source(channel, price_source) -> PriceList:
    sale_channel = get_sale_channel_by_source(channel, price_source)
    return PriceList.objects.filter(sale_channel=sale_channel, country=sale_channel.country).latest("modified_on")


def get_sale_channel_by_source(channel, price_source) -> SaleChannel:
    return SaleChannel.objects.get(channel=channel, price_source=price_source, customer_representation=None)


def get_verified_only_markets(channel_ids) -> set[tuple[int, int]]:
    """(channel_id, country_id) whose general price list is only for verified customers: a new price there must carry
    ``is_only_for_verified_user``. With several general sale channels in one market, one flagged is enough."""
    return set(
        SaleChannel.objects.filter(
            channel_id__in=channel_ids, customer_representation__isnull=True, is_only_for_verified_user=True
        ).values_list("channel_id", "country_id")
    )
