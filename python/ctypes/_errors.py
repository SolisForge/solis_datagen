# =============================================================================
# Project: SOLIS_DATAGEN
#
#
#
# Author    Meltwin (github@meltwin.fr)
# Date      09/04/2026 (created 09/04/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================


# =============================================================================
class TypeExtractionError(Exception):
    """
    If we could not match the type string
    """

    def __init__(self, type_str: str) -> None:
        super().__init__(f'Could not extract type info from "{type_str}"')
