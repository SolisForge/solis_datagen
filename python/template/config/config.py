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
from logging import getLogger
from pathlib import Path
from solis.utils.logging import pretty_error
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

    # -------------------------------------------------------------------------
    def __init__(self, dataset_dir: Path) -> None:
        self.input_dir = dataset_dir
        """ Root directory containing all files """
        self.logger = getLogger("DataConfig")
        self.logger.debug(f"Loading from {self.input_dir}")

        self.views = self._load_views()
        """ C++ headers template """
        self.models = self._load_models()
        """ Model configurations """
        self.values = self._load_values()
        """ Values configurations """

    # -------------------------------------------------------------------------
    def _load_views(self) -> Map[View]:
        """
        Load views from dataset directory
        """
        out: Map[View] = {}
        for file in self.input_dir.joinpath("views").glob("*.hpp"):
            name = file.stem
            self.logger.debug(f"Found view {file} -> View[{name}]")
            try:
                with file.open("r") as template:
                    out[name] = View(name, template.read())
            except Exception as e:
                pretty_error(getLogger(f"View[{name}]"), e)
        return out

    # -------------------------------------------------------------------------
    def _load_models(self) -> Map[Model]:
        """
        Load models from dataset directory
        """
        out: Map[Model] = {}
        for file in self.input_dir.joinpath("models").glob("*.yml"):
            name = file.stem
            self.logger.debug(f"Found model {file} -> Model[{name}]")
            try:
                with file.open("r") as model:
                    out[name] = Model(self.views, name, safe_load(model))
            except ModelFormatError as e:
                pretty_error(getLogger(f"Model[{name}]"), e)
        return out

    # -------------------------------------------------------------------------
    def _load_values(self) -> Map[list[ValueGroup]]:
        """
        Load values from dataset directories
        """
        out: Map[list[ValueGroup]] = {}
        for file in self.input_dir.joinpath("values").glob("*.yml"):
            name = file.stem
            self.logger.debug(f"Found values {file}")
            try:
                with file.open("r") as values:
                    out[name] = []
                    data: YAMLContent = safe_load(values)
                    for group in data.get("groups", []):
                        grp = ValueGroup(group, self.models)
                        self.logger.debug(
                            f"  + Found group of {len(grp.values)} values and model {grp.model}"
                        )
                        out[name].append(grp)
            except ModelFormatError as e:
                pretty_error(getLogger(f"Values[{name}]"), e)
        return out

    # -------------------------------------------------------------------------
    @property
    def n_values(self) -> int:
        """Return the total number of value group to generate"""
        return sum([len(v) for v in self.values.values()])
