# SPDX-License-Identifier: GPL-3.0-only

cmake_minimum_required(VERSION 3.20)
project(ddm-conformance-adapter LANGUAGES CXX)
find_package(DDMCore CONFIG REQUIRED)
add_executable(ddm-conformance-adapter main.cpp)
target_link_libraries(ddm-conformance-adapter PRIVATE DDM::Core)

option(DDM_LAZY_CASES "Build the 19 DDM-01 observations against a compatible core" OFF)
if(DDM_LAZY_CASES)
    add_executable(ddm-lazy-adapter ../lazy_adapter.cpp)
    target_link_libraries(ddm-lazy-adapter PRIVATE DDM::Core)
endif()
