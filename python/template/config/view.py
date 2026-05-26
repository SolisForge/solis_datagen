# =============================================================================
# Project: SOLIS_DATAGEN
#
# View representation object
#
# Author    Meltwin (github@meltwin.fr)
# Date      10/05/2026 (created 10/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================
from logging import getLogger
from typing import Any

from .field import FieldsSet


# =============================================================================
def format_value(v: Any) -> str:
    match v:
        case str():
            return f'"{v}"'
        case list():
            return "{" + ",".join(format_value(c) for c in v) + "}"  # type: ignore
        case bool():
            return "1" if v else "0"

        case _:
            return f"{v}"


# =============================================================================
class View:
    """
    Metadata about a view
    """

    # ---------------------------------------------------------------
    def __init__(self, name: str, text: str) -> None:
        self.name = name
        """ Name of the view """
        self.logger = getLogger(f"View[{self.name}]")
        """ Logger for this view """

        self.text = text
        """ Content of the file """
        self.fields = FieldsSet()
        """ Fields of this view """

        # Add fields from the
        self.fields.extend_from_text(text)

    # ---------------------------------------------------------------
    def apply(self, model_fields: FieldsSet) -> str:
        """
        Apply the given parameters on the view
        """
        self.logger.debug(f"Applying view with field set: {model_fields}")
        self.logger.debug(f"and internal set {self.fields}")

        complete_fields = model_fields + self.fields

        # Get replacement list
        replace = complete_fields.resolve_all({})

        # Get string with all variables replaced
        out = self.text
        for template, value in replace.items():
            out = out.replace(template, format_value(value))
        return out

    # ---------------------------------------------------------------
    def get_view_parameters(self) -> list[str]:
        """
        Get the list of parameters required by this view.
        """
        return [f.template for f in self.fields.get_parameters()]
