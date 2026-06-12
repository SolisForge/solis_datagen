# =============================================================================
# Project: SOLIS_DATAGEN
#
# Value representation
#
# Author    Meltwin (github@meltwin.fr)
# Date      10/05/2026 (created 10/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================
from typing import Any

from ._common import Map, YAMLContent
from ._errors import ValueFormatError
from .model import Model


# =============================================================================
class ValueGroup:

    # ---------------------------------------------------------------
    def __init__(self, content: YAMLContent, models: Map[Model]) -> None:
        self.model = self.__get_model(content, models)
        """ Model to use """
        self.values = self.__get_values(content)
        """ Values for this group """
        self.parameters = self.__get_parameters(content)
        """ Parameters to call the model with """

    # ---------------------------------------------------------------
    @staticmethod
    def __get_model(content: YAMLContent, models: Map[Model]) -> Model:
        """
        Get the model to use to export these values
        """
        if "model" not in content:
            raise ValueFormatError('No "model" attribute in value group')
        if content["model"] not in models:
            raise ValueFormatError(f"The model {content['model']} does not exist !")
        return models[content["model"]]
    
    # ---------------------------------------------------------------
    @staticmethod
    def __get_parameters(content: YAMLContent) -> Map[Any]:
        """
        Get the parameters for the value group
        """
        return content.get("parameters", {})

    # ---------------------------------------------------------------
    @staticmethod
    def __get_values(content: YAMLContent) -> Map[Any]:
        """
        Load the values
        """
        if "values" not in content:
            raise ValueFormatError('No "values" attribute in value group')
        values: Map[Any] = content["values"]

        if len(values.keys()) == 0:
            raise ValueFormatError("No values for this group")

        # Check if all values have the same type
        keys = list(values.keys())
        value_type = type(values[keys[0]])  # type: ignore
        for key in keys[1:]:
            if (t := type(values[key])) != value_type:  # type: ignore
                raise ValueFormatError(f"Got value of type {t}, expected {value_type}")
        return values
