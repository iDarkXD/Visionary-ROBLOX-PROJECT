"""The whole radio station."""

import antenna
import garages
import quarters
import rooms
import shell
import wall
import yard


def build(k):
    for part in (wall, shell, rooms, antenna, quarters, garages, yard):
        part.build(k)
