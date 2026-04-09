# =============================================================================
# Project: SOLIS_DATAGEN
#
# Function to fetch the type modifiers from a string
#
# Author    Meltwin (github@meltwin.fr)
# Date      09/04/2026 (created 09/04/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================
from dataclasses import dataclass
from re import compile

from . import type_info as TI, types_enum as TE
from ._errors import TypeExtractionError


_TYPE_EXTRACTOR = compile(
    r"^(const )?(unsigned )?([a-zA-Z0-9_]+)(?:<(.*)>)?(const )?(\*)?(\[\])?"
)
""" Regex to extract informations about the given type """


# =============================================================================
@dataclass(slots=True)
class ExtractedParts:
    """
    Parts extracted from the type string
    """

    const: str = ""
    unsigned: str = ""
    name: str = ""
    template_params: str = ""
    const_after: str = ""
    pointer: str = ""
    array: str = ""


# =============================================================================
# Type info builders
# =============================================================================
def parse_cxx_type(type_str: str) -> TI.CxxTypeInfo:
    """
    Parse the given string to get the type
    """
    parts = __extract_from_type_string(type_str)

    if (integral_enum := TE.get_integral_enum(parts.name)) is not None:
        return __parse_integral_type(parts, integral_enum)

    return TI.CxxTypeInfo(parts.name, TE.CxxTypeEnum.OTHER, parts.const == "const ")


# =============================================================================
def __parse_integral_type(
    parts: ExtractedParts, enum: TE.CxxTypeEnum
) -> TI.IntegralType:
    return TI.IntegralType(
        parts.name,
        enum,
        len(parts.const) > 0,
        len(parts.unsigned) > 0 or parts.name.startswith("uint"),
    )


# =============================================================================
# Type extraction from string
# =============================================================================
def __extract_from_type_string(type_str: str) -> ExtractedParts:
    """
    Extract the components from the type string
    """
    if (m := _TYPE_EXTRACTOR.match(type_str)) is None:
        raise TypeExtractionError(type_str)

    # Extract groups from match
    parts = ExtractedParts()

    parts.const = m.group(1)
    parts.unsigned = m.group(2)
    parts.name = m.group(3)
    parts.template_params = m.group(4)
    parts.const_after = m.group(5)
    parts.pointer = m.group(6)
    parts.array = m.group(7)

    return parts
