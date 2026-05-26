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
from re import compile

from ._common import Context
from ._errors import TemplateGenerationError

VARIABLE_EXTRACT = compile(r"\$\{([a-zA-Z][a-zA-Z0-9_]*)\}")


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

        self.variables = {m: f"${{{m}}}" for m in VARIABLE_EXTRACT.findall(text)}
        """ Mapping of variables contained in the view file """

    # ---------------------------------------------------------------
    def apply(self, context: Context) -> str:
        """
        Apply the given parameters on the view
        """
        self.logger.debug(f"Applying view with context {context}")
        # Get replacement list
        replace: Context = {}
        for param_name, template in self.variables.items():
            if param_name not in context:
                raise TemplateGenerationError(
                    f'Missing parameter "{param_name}" value for this view'
                )
            replace[template] = context[param_name]

        # Get string with all variables replaced
        out = self.text
        for template, value in replace.items():
            out = out.replace(template, value)
        return out
