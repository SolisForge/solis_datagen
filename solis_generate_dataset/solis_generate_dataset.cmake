# =============================================================================
# Project: SOLIS_DATAGEN
# 
# CMake binding to generate a dataset
# 
# Author    Meltwin (github@meltwin.fr)
# Date      12/06/2026 (created 26/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2026 
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================

set(DATASET_GENERATORS "TEMPLATE")
set(DATASET_GENERATOR_MODULE "solis.datagen")
set(DATASET_GENERATOR_ADDITIONAL_ARGS "")

cmake_language(GET_MESSAGE_LOG_LEVEL LOG_LEVEL)
if ("${LOG_LEVEL}" STREQUAL "DEBUG")
    set(PYTHON_LOG_LEVEL "--debug")
endif()

# =============================================================================
# Generate a dataset 
# =============================================================================
function (solis_generate_dataset _type _target _out_dir)
    cmake_parse_arguments("" "" "" "" ${ARGN})

    if ("${_type}" STREQUAL "TEMPLATE")
        __solis_generate_dataset_with_template("${_target}" _gen_dir ${_UNPARSED_ARGUMENTS})
    else()
        log_error("No generator selected: please use one of ${DATASET_GENERATORS}")
    endif()
    set("${_out_dir}" "${_gen_dir}" PARENT_SCOPE)

endfunction() 

# =============================================================================
# Generate a dataset through the template engine
# =============================================================================
function(__solis_generate_dataset_with_template _target _out_dir)
    cmake_parse_arguments("" "" "DIRECTORY;HEADER_DIRECTORIES" "" ${ARGN})
    log_target(${_target} "TEMPLATE dataset generation")

    if ("${_DIRECTORY}" STREQUAL "")
        log_error("No directory given for dataset generation !")
    endif()
    set(input_dir "${PROJECT_SOURCE_DIR}/${_DIRECTORY}")
    log_debug("Using dataset directory ${input_dir}")
    log_debug("Using generator ${DATASET_GENERATOR_MODULE}.template")

    # Set header directories*
    set(gen_dir "${PROJECT_BINARY_DIR}/datagen")
    if (NOT "${_HEADER_DIRECTORIES}" STREQUAL "")
        set(gen_dir "${gen_dir}/${_HEADER_DIRECTORIES}")
    endif()

    set("${_out_dir}" "${gen_dir}" PARENT_SCOPE)

    # Add custom target to generate the dataset
    add_custom_target( "${_target}" ALL
        COMMAND python3 -m ${DATASET_GENERATOR_MODULE}.template
        -s ${input_dir} 
        -b "${gen_dir}"
        ${PYTHON_LOG_LEVEL}
        ${DATASET_GENERATOR_ADDITIONAL_ARGS}
        COMMENT "Generating dataset ${_target} (TEMPLATE)"
    )
endfunction()
