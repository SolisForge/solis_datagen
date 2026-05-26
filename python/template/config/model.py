# =============================================================================
# Project: SOLIS_DATAGEN
#
#
#
# Author    Meltwin (github@meltwin.fr)
# Date      10/05/2026 (created 10/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================
from logging import getLogger
from typing import Any

from ._common import Context, Map, YAMLContent
from ._errors import ModelFormatError
from .field import Field
from .view import View


# =============================================================================
class Model:
    """
    Metadata about a model
    """

    # -------------------------------------------------------------------------
    def __init__(
        self,
        views: Map[View],
        name: str,
        content: YAMLContent,
    ) -> None:
        self.name = name
        self.logger = getLogger(f"Model[{name}]")
        # Extract informations
        self.view = self.__get_view(views, content)
        """ View to use to apply this model """
        self.parameters = self.__get_parameters(content)
        """ List of parameters of this model """
        self.fields = self.__get_fields(content)
        """ List of the fields of this model """

        # Check model
        self.__check_fields_with_view()

    # -------------------------------------------------------------------------
    def apply(self, name: str, value: object, parameters: Map[Any]) -> str:
        """
        Apply this model to the given value
        """
        self.logger.info(f"Applying model to value {name} [{type(value).__name__}]")

        # Compute list of parameters to send to the view
        view_context: Context = parameters
        view_context["name"] = name
        view_context["value"] = value

        # Register computed fields
        for name, field in self.fields.items():
            view_context[name] = field.resolve(view_context)

        return self.view.apply(view_context)

    # -------------------------------------------------------------------------
    # Config parser
    # -------------------------------------------------------------------------
    @staticmethod
    def __get_view(views: Map[View], content: YAMLContent) -> View:
        """
        Return the corresponding View object
        """
        if "view" not in content:
            raise ModelFormatError('Attribute "view" is not set')
        if (view_name := content["view"]) not in views:
            raise ModelFormatError(f'View "{view_name}" does not exist in dataset')
        return views[view_name]

    # -------------------------------------------------------------------------
    @staticmethod
    def __get_parameters(content: YAMLContent) -> list[str]:
        """
        Return the list of parameters as declared in the file.
        """
        if "parameters" not in content:
            return []

        # Check value of list to ensure there are only strings
        params = content["parameters"]
        for value in params:
            if not isinstance(value, str):
                raise ModelFormatError(f'Parameters "{value}" is not a string ')
        return params

    # -------------------------------------------------------------------------
    @staticmethod
    def __get_fields(content: YAMLContent) -> Map[Field]:
        """
        Get the exposed fields for this model
        """
        if "fields" not in content:
            raise ModelFormatError("The model does not contain any fields")
        # Check fields is a map

        if not isinstance(content["fields"], dict):
            raise ModelFormatError("Model's fields must be a map")

        # Check every element is a string
        tmp_fields: dict[str, Any] = content["fields"]  # type: ignore
        for elem in tmp_fields.values():
            if not isinstance(elem, str):
                raise ModelFormatError(
                    f"A field's value must be a string ({elem} is {type(elem)})"
                )

        fields: dict[str, str] = tmp_fields
        return {name: Field(value) for name, value in fields.items()}

    # -------------------------------------------------------------------------
    def __check_fields_with_view(self) -> None:
        """
        Check if model's fields are compatible with the view parameters.

        The set of the view parameters must be contained within the set of
        fields.
        """
        view_params: set[str] = set(self.view.variables.keys())
        fields: set[str] = set(
            list(self.fields.keys()) + self.parameters + ["name", "value"]
        )

        for param in view_params:
            if param not in fields:
                raise ModelFormatError(f'Missing field "{param}" in model')

    # -------------------------------------------------------------------------
    # Operators
    # -------------------------------------------------------------------------
    def __str__(self) -> str:
        return f"Model[{self.name}]"
