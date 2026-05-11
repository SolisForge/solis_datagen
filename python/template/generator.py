# =============================================================================
# Project: SOLIS_DATAGEN
#
# Dataset generator class
#
# Author    Meltwin (github@meltwin.fr)
# Date      10/05/2026 (created 10/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================
from pathlib import Path
from typing import TextIO

from .config import Configuration, ValueGroup


# =============================================================================
class DatasetGenerator:
    """
    Dataset generator from templates
    """

    # ---------------------------------------------------------------
    def __init__(self, dataset_dir: Path, build_dir: Path) -> None:
        self.data_dir = dataset_dir
        """ Directory containing the dataset information """
        self.build_dir = build_dir
        """ Directory in which to export the generated headers """

        self.config = Configuration(self.data_dir)
        """ Dataset configuration """

    # ---------------------------------------------------------------
    def generate(self) -> None:
        """
        Generate all datasets
        """
        for 

    # ---------------------------------------------------------------
    def _generate_header(self, values: list[ValueGroup]) -> str:
        """
        Generate an header file for several values
        """

    # ---------------------------------------------------------------
    def _generate_group(self, values: ValueGroup) -> str:
        """
        Generate the output for one group
        """
        out = ""
        model = self.config.models[values.model]
        for value in values.values:
            out += model.apply(value, {})
        return out
