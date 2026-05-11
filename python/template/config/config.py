# =============================================================================
# Project: SOLIS_DATAGEN
#
# Main dataset configuration
#
# Author    Meltwin (github@meltwin.fr)
# Date      10/05/2026 (created 10/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================
from pathlib import Path
from yaml import safe_load

from ._common import Map, YAMLContent
from ._errors import ModelFormatError
from .model import Model
from .value import ValueGroup
from .view import View


# =============================================================================
class Configuration:
    """
    Configuration files for this dataset
    """

    # ---------------------------------------------------------------
    def __init__(self, dataset_dir: Path) -> None:
        self.input_dir = dataset_dir
        """ Root directory containing all files """

        self.views = self._load_views()
        """ C++ headers template """
        self.models = self._load_models()
        """ Model configurations """

    # ---------------------------------------------------------------
    def _load_views(self) -> Map[View]:
        """
        Load views from dataset directory
        """
        out: Map[View] = {}
        for file in self.input_dir.joinpath("views").glob("*.hxx"):
            with file.open("r") as template:
                out[file.stem] = View(template.read())
        return out

    # ---------------------------------------------------------------
    def _load_models(self) -> Map[Model]:
        """
        Load models from dataset directory
        """
        out: Map[Model] = {}
        for file in self.input_dir.joinpath("models").glob("*.yml"):
            name = file.stem
            try:
                with file.open("r") as model:
                    data: YAMLContent = safe_load(model)
                    out[name] = Model(self.views, data)
            except ModelFormatError as e:
                print(f"Model[{name}]: " + str(e.args))
        return out

    # ---------------------------------------------------------------
    def _load_values(self) -> Map[list[ValueGroup]]:
        """
        Load values from dataset directories
        """
        out: Map[list[ValueGroup]] = {}
        for file in self.input_dir.joinpath("values").glob("*.yml"):
            name = file.stem
            try:
                with file.open("r") as values:
                    out[name] = []
                    data: YAMLContent = safe_load(values)
                    for group in data.get("groups", []):
                        out[name].append(ValueGroup(group))
            except ModelFormatError as e:
                print(f"Values[{name}]: " + str(e.args))
        return out
