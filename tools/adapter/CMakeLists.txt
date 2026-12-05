# SPDX-License-Identifier: GPL-3.0-only

cmake_minimum_required(VERSION 3.20)
project(ddm-conformance-adapter LANGUAGES CXX)
find_package(DDMCore CONFIG REQUIRED)
add_executable(ddm-conformance-adapter main.cpp)
target_link_libraries(ddm-conformance-adapter PRIVATE DDM::Core)
