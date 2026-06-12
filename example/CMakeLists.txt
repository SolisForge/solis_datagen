# =============================================================================
# Project: SOLIS_DATAGEN
# 
# Example dataset generation
# 
# Author    Meltwin (github@meltwin.fr)
# Date      12/06/2026 (created 26/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026 
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================

# Generate example dataset
solis_generate_dataset(TEMPLATE example-dataset _gen_dir
    DIRECTORY "example/dataset"
    HEADER_DIRECTORIES "solis_datagen/test"
)
message("Generating dataset header as ${_gen_dir}/")
