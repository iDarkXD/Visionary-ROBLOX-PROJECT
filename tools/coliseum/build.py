"""The whole coliseum."""

import arena
import crown
import facade
import hall
import outside
import stands


def build(k):
    for part in (facade, stands, hall, crown, outside, arena):
        part.build(k)
