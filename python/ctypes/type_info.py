# =============================================================================
# Project: SOLIS_DATAGEN
#
# Type info container
#
# Author    Meltwin (github@meltwin.fr)
# Date      09/04/2026 (created 09/04/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================
from dataclasses import dataclass, field

from .types_enum import CxxTypeEnum


# =============================================================================
@dataclass
class CxxTypeInfo:
    """
    Container for a type info
    """

    # Basic informations
    name: str
    enum: CxxTypeEnum

    const: bool = False
    """ Is the value const """


# =============================================================================
@dataclass
class IntegralType(CxxTypeInfo):
    """
    Type info for integral types
    """

    unsigned: bool = False


# =============================================================================
@dataclass
class TemplatedTypeInfo(CxxTypeInfo):
    """
    Container for a template type
    """

    params: list[CxxTypeInfo] = field(default_factory=list[CxxTypeInfo])
    """ Template parameters """
