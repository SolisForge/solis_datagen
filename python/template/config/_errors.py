# =============================================================================
# Project: SOLIS_DATAGEN
#
# Data generation errors
#
# Author    Meltwin (github@meltwin.fr)
# Date      10/05/2026 (created 10/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================


# =============================================================================
class ModelFormatError(Exception):
    """
    The model description is invalid
    """


# =============================================================================
class TemplateGenerationError(Exception):
    """
    Error when generating from template
    """


# =============================================================================
class ValueFormatError(Exception):
    """
    The value description is invalid
    """
