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
from pathlib import Path
from solis.utils.imports import import_module
from typing import Any

from ._common import Map, YAMLContent
from ._errors import ModelFormatError
from .field import FieldsSet, to_var
from .view import View

VALUE_NAME_FIELD = r"${name}"
VALUE_VALUE_FIELD = r"${value}"


# =============================================================================
class _Tags:
    VIEW = "view"
    PARAMETERS = "parameters"
    FIELDS = "fields"
    FORMATS = "formats"
    IMPORTS = "imports"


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
        self.formats = self.__get_formats(content)
        """ List of special formats for this model """
        self.py_libraries = self.__get_py_to_import(content)
        """ List of python imports to make """

        # Extra information
        self.start_lines = self.__get_start_lines(content)
        """ Lines to put at the start of the generated file """
        self.end_lines = self.__get_end_lines(content)
        """ Lines to put at the end of the generated file """

        # Check model
        self.__check_fields_with_view()

    # -------------------------------------------------------------------------
    def apply(
        self, resource_dir: Path, name: str, value: object, parameters: Map[Any]
    ) -> str:
        """
        Apply this model to the given value
        """
        self.logger.info(f"Applying model to value {name} [{type(value).__name__}]")

        # Compute list of parameters to send to the view
        fields = FieldsSet(list(self.fields.fields))
        fields.add_constant("name", name)
        fields.add_constant("value", f"{value}")

        # Set constant parameters
        for param_name, param_val in parameters.items():
            fields.add_constant(param_name, f"{param_val}")

        # Import files
        global_map: dict[str, Any] = {}
        for py_lib in self.py_libraries:
            mod_name, value = import_module(resource_dir.joinpath("resources", py_lib))
            global_map[mod_name] = value

        return self.view.apply(fields, self.formats, global_map)

    # -------------------------------------------------------------------------
    # Config parser
    # -------------------------------------------------------------------------
    @staticmethod
    def __get_view(views: Map[View], content: YAMLContent) -> View:
        """
        Return the corresponding View object
        """
        if _Tags.VIEW not in content:
            raise ModelFormatError(f'Attribute "{_Tags.VIEW}" is not set')
        if (view_name := content[_Tags.VIEW]) not in views:
            raise ModelFormatError(f'View "{view_name}" does not exist in dataset')
        return views[view_name]

    # -------------------------------------------------------------------------
    @staticmethod
    def __get_parameters(content: YAMLContent) -> list[str]:
        """
        Return the list of parameters as declared in the file.
        """
        if _Tags.PARAMETERS not in content:
            return []

        # Check value of list to ensure there are only strings
        params = content[_Tags.PARAMETERS]
        for value in params:
            if not isinstance(value, str):
                raise ModelFormatError(f'Parameters "{value}" is not a string ')
        return [f"${{{p}}}" for p in params]

    # -------------------------------------------------------------------------
    @staticmethod
    def __get_fields(content: YAMLContent) -> FieldsSet:
        """
        Get the exposed fields for this model
        """
        if _Tags.FIELDS not in content:
            raise ModelFormatError("The model does not contain any fields")
        # Check fields is a map
        if not isinstance(content[_Tags.FIELDS], dict):
            raise ModelFormatError("Model's fields must be a map")

        fields = FieldsSet()
        fields_map: dict[str, Any] = content[_Tags.FIELDS]  # type: ignore
        for name, value in fields_map.items():
            fields.append_any_field(value, name)
        return fields

    # -------------------------------------------------------------------------
    def __check_fields_with_view(self) -> None:
        """
        Check if model's fields are compatible with the view parameters.

        The set of the view parameters must be contained within the set of
        fields.
        """
        view_params: set[str] = set(self.view.get_view_parameters())
        fields: set[str] = set(
            list(self.fields.get_known_fields_names())
            + self.parameters
            + [VALUE_NAME_FIELD, VALUE_VALUE_FIELD]
        )

        for param in view_params:
            if param not in fields:
                raise ModelFormatError(f'Missing field "{param}" in model')

    # -------------------------------------------------------------------------
    @staticmethod
    def __get_formats(content: YAMLContent) -> Map[str]:
        """
        Get the special format for some fields
        """
        if _Tags.FORMATS not in content:
            return {}

        # Check formats is a map
        if not isinstance(content[_Tags.FORMATS], dict):
            raise ModelFormatError("Model's formats must be a map")

        return {to_var(n): v for n, v in content[_Tags.FORMATS].items()}  # type: ignore

    # -------------------------------------------------------------------------
    @staticmethod
    def __get_py_to_import(content: YAMLContent) -> list[str]:
        """
        Get the list of python files to import
        """
        if _Tags.IMPORTS not in content:
            return []

        if not isinstance(content[_Tags.IMPORTS], list):
            raise ModelFormatError("Model's python libraries should be a list")
        return content[_Tags.IMPORTS]  # type: ignore

    # -------------------------------------------------------------------------
    @staticmethod
    def __get_start_lines(content: YAMLContent) -> list[str]:
        """
        Get start lines as expected by the model
        """
        if "start_lines" not in content:
            return []

        # Check formats is a map
        if not isinstance(content["start_lines"], list):
            raise ModelFormatError("Model's start list block must be a list")

        return content["start_lines"]  # type: ignore

    # -------------------------------------------------------------------------
    @staticmethod
    def __get_end_lines(content: YAMLContent) -> list[str]:
        """
        Get end lines as expected by the model
        """
        if "end_lines" not in content:
            return []

        # Check formats is a map
        if not isinstance(content["end_lines"], list):
            raise ModelFormatError("Model's end list block must be a list")

        return content["end_lines"]  # type: ignore

    # -------------------------------------------------------------------------
    # Operators
    # -------------------------------------------------------------------------
    def __str__(self) -> str:
        return f"Model[{self.name}]"
