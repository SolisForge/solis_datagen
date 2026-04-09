# =============================================================================
# Project: SOLIS_DATAGEN
#
# Standard C++ types enumeration
#
# Author    Meltwin (github@meltwin.fr)
# Date      09/04/2026 (created 09/04/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================
from enum import auto, Enum


# =============================================================================
class CxxTypeEnum(Enum):
    """
    Standard types enum representation
    """

    # Integral types
    # ---------------------------------------------------------------
    BYTE = auto()
    SHORT = auto()
    INT = auto()
    LONG = auto()

    # Floating types
    # ---------------------------------------------------------------
    FLOAT = auto()
    DOUBLE = auto()

    # Container types
    # ---------------------------------------------------------------
    C_ARRAY = auto()
    CXX_ARRAY = auto()
    CXX_VECTOR = auto()

    # Other
    # ---------------------------------------------------------------
    OTHER = auto()


# =============================================================================
def get_integral_enum(type_name: str) -> CxxTypeEnum | None:
    """
    Return whether the given type is an integral standard type
    """
    match type_name:
        case "byte" | "int8_t" | "uint8_t":
            return CxxTypeEnum.BYTE
        case "short" | "int16_t" | "uint16_t":
            return CxxTypeEnum.SHORT
        case "int" | "int32_t" | "uint32_t":
            return CxxTypeEnum.INT
        case "long" | "int64_t" | "uint64_t":
            return CxxTypeEnum.LONG
        case _:
            return None
