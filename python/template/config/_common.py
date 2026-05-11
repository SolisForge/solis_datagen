# =============================================================================
# Project: SOLIS_DATAGEN
#
# Common types for the configuration part.
#
# Author    Meltwin (github@meltwin.fr)
# Date      10/05/2026 (created 10/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================
from typing import Any, TypeVar

_T = TypeVar("_T")

Context = dict[str, Any]
Map = dict[str, _T]
YAMLContent = dict[str, Any]
