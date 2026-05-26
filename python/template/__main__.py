# =============================================================================
# Project: SOLIS_DATAGEN
#
# Dataset generator by template entrypoint
#
# Author    Meltwin (github@meltwin.fr)
# Date      24/05/2026 (created 24/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================
from argparse import ArgumentParser, Namespace
import logging
import logging.config
from pathlib import Path
from solis.resources import LOGGER_CONF

from .generator import DatasetGenerator


# =============================================================================
def parse_args() -> Namespace:
    parser = ArgumentParser()

    parser.add_argument(
        "-s",
        "--source",
        type=Path,
        help="Directory containing the models, values and views directories",
        required=True,
    )
    parser.add_argument(
        "-b",
        "--build",
        type=Path,
        help="Build directory",
        required=True,
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logs",
    )

    return parser.parse_args()


# =============================================================================
if __name__ == "__main__":
    args = parse_args()
    logging.config.fileConfig(LOGGER_CONF)
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)

    logger = logging.getLogger("SolisData")
    logger.info(" Dataset generation ".center(80, "="))
    DatasetGenerator(args.source, args.build).generate_hxx()
    logger.info(" Generation END ".center(80, "="))
