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
    def generate(self, extension: str) -> None:
        """
        Generate all datasets
        """
        self.logger.info(f"Generating dataset [{self.config.n_values} value group(s)]")
        # Generate all value groups
        for group_name, groups in self.config.values.items():

            # Setup output file
            output_file = self.build_dir.joinpath(group_name + extension).absolute()
            self.logger.info(f"Generating {output_file}")
            output_file.parent.mkdir(parents=True, exist_ok=True)

            # Write file content
            with output_file.open("w+") as header:
                header.write(self._generate_groups(groups))

    # ---------------------------------------------------------------
    def generate_hxx(self) -> None:
        """
        Generate a C++ header file from the given dataset
        """
        self.logger.info(f"Generating dataset [{self.config.n_values} value group(s)]")
        # Generate all value groups
        for group_name, groups in self.config.values.items():

            # Setup output file
            output_file = self.build_dir.joinpath(group_name + ".hpp").absolute()
            self.logger.info(f"Generating {output_file}")
            output_file.parent.mkdir(parents=True, exist_ok=True)

            # Write file content
            with output_file.open("w+") as header:
                UUID = f"SOLIS_DATAGEN_{group_name.upper().replace(" ", "_").replace("-", "_")}"
                header.write(f"#ifndef {UUID}\n")
                header.write(f"#define {UUID}\n")
                header.write(self._generate_groups(groups))
                header.write(f"#endif // guard {UUID}\n")

    # ---------------------------------------------------------------
    def _generate_groups(self, groups: list[ValueGroup]) -> str:
        """
        Generate the several groups
        """
        return "\n".join(self._generate_group(v) for v in groups)

    # ---------------------------------------------------------------
    def _generate_group(self, values: ValueGroup) -> str:
        """
        Generate the output for one group
        """
        out = "\n".join(values.model.start_lines)
        for value_name, value in values.values.items():
            out += values.model.apply(
                self.data_dir,
                value_name,
                value,
                values.parameters,
            )
        out += "\n".join(values.model.end_lines)
        return out
