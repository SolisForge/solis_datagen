# =============================================================================
# Project: SOLIS_DATAGEN
#
# Field representation
#
# Author    Meltwin (github@meltwin.fr)
# Date      10/05/2026 (created 10/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================
from dataclasses import dataclass

from ._common import Context


# =============================================================================
@dataclass(slots=True)
class Field:
    fmt: str

    # ---------------------------------------------------------------
    def resolve(self, context: Context) -> str:
        return self.fmt
