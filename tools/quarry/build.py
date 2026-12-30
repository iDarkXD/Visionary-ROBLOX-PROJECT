"""The whole quarry with its mine, in the order that its pieces need."""

import inside
import mine
import pit
import portal
import yard


def build(k):
    for part in (pit, portal, mine, inside, yard):
        part.build(k)
