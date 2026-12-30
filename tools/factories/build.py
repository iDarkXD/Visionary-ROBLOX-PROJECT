"""Everything of the zone of the factories, in one."""

import arms
import cannery
import cars
import cement
import chemical
import ground
import mill
import sawmill
import steel


def build(k):
    for part in (steel, chemical, cars, arms, cement, mill, cannery, sawmill, ground):
        part.build(k)
