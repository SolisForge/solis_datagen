# =============================================================================
# Project: SOLIS_DATAGEN
# 
# Configuration file for this project
# 
# Author    Meltwin (github@meltwin.fr)
# Date      26/05/2026 (created 10/05/2026)
# Version   1.0.0
# Copyright Solis Forge | 2025 
#           Distributed under MIT License (https://opensource.org/licenses/MIT)
# =============================================================================
cmake_minimum_required(VERSION 3.25)
project(solis_datagen)

find_package(solis_cmake REQUIRED)
set(CMAKE_CXX_STANDARD 17)

add_solis_python("solis.datagen" python)

include("example/CMakeLists.txt")

solis_install()