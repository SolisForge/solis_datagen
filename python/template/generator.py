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
from logging import getLogger
from pathlib import Path

from .config import Configuration, ValueGroup


# =============================================================================
class DatasetGenerator:
    """
    Dataset generator from templates
    """

    # ---------------------------------------------------------------
    def __init__(self, dataset_dir: Path, build_dir: Path) -> None:
        self.logger = getLogger("SolisData")
        """ Logger of the generator """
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
        self.logger.info(f"Generating dataset [{self.config.n_values} value group(s)]")
        # Generate all value groups
        for group_name, groups in self.config.values.items():
            output_file = self.build_dir.joinpath(group_name + ".hpp").absolute()
            self.logger.info(f"Generating {output_file}")
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with self.build_dir.joinpath(group_name + ".hpp").open("w+") as header:
                header.write(self._generate_header(group_name, groups))

    # ---------------------------------------------------------------
    def _generate_header(self, file_name: str, groups: list[ValueGroup]) -> str:
        """
        Generate an header file for several values
        """
        UUID = f"SOLIS_DATAGEN_{file_name.upper().replace(" ", "_").replace("-", "_")}"
        return (
            f"#ifndef {UUID}\n"
            + f"#define {UUID}\n"
            + "\n".join(self._generate_group(v) for v in groups)
            + "#endif"
        )

    # ---------------------------------------------------------------
    def _generate_group(self, values: ValueGroup) -> str:
        """
        Generate the output for one group
        """
        out = ""
        for value_name, value in values.values.items():
            out += values.model.apply(value_name, value, {})
        return out
