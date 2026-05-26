# =============================================================================
# Project: SOLIS_DATAGEN
# 
# Example dataset generation
# 
# Author    Meltwin (github@meltwin.fr)
# Date      26/05/2026 (created 26/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026 
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================

# Test generate example
add_custom_target( "exemple_dataset" ALL
    COMMAND python3 -m template
        -s ${CMAKE_CURRENT_LIST_DIR}/dataset 
        -b ${PROJECT_BINARY_DIR}
        --debug
    WORKING_DIRECTORY ${PROJECT_SOURCE_DIR}/python/
)