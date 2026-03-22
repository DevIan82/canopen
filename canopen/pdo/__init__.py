import itertools
import logging
from collections.abc import Iterator

from canopen import node
from canopen.pdo.base import PdoBase, PdoMap, PdoMaps, PdoVariable


__all__ = [
    "PdoBase",
    "PdoMap",
    "PdoMaps",
    "PdoVariable",
    "PDO",
    "RPDO",
    "TPDO",
]

logger = logging.getLogger(__name__)


class PDO(PdoBase):
    """
    Combined PDO view (RX + TX) without corrupting internal mappings.
    """

    def __init__(self, node, rpdo: PdoBase, tpdo: PdoBase):
        super(PDO, self).__init__(node)

        self.rx = rpdo.map
        self.tx = tpdo.map

        # Do NOT mix keys — keep maps separate
        self.map = None  # disable inherited behavior

    # ----------------------------
    # Safe access
    # ----------------------------
    def __getitem__(self, key: int):
        """
        Deterministic resolution:
        - First try RX
        - Then TX
        """
        if not isinstance(key, int):
            raise TypeError(f"PDO key must be int, got {type(key)}")

        # Try RX first
        try:
            return self.rx[key]
        except KeyError:
            pass

        # Then TX
        try:
            return self.tx[key]
        except KeyError:
            pass

        raise KeyError(f"PDO {key} not found in RX or TX maps")

    # ----------------------------
    # Explicit OD access (recommended)
    # ----------------------------
    def by_od_index(self, index: int):
        """
        Explicit OD resolution across RX and TX.
        """
        try:
            return self.rx[index]
        except KeyError:
            pass

        try:
            return self.tx[index]
        except KeyError:
            pass

        raise KeyError(f"OD index {hex(index)} not found in RX or TX")

    # ----------------------------
    # Iteration (consistent)
    # ----------------------------
    def __iter__(self) -> Iterator[int]:
        """
        Iterate over PDO numbers only (not OD indexes).
        """
        return itertools.chain(self.rx, self.tx)

    def __len__(self) -> int:
        return len(self.rx) + len(self.tx)