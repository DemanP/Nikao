cmake_minimum_required(VERSION 3.20)
project(MyModule_External)

# Set to use specific python installation (if you have multiple)
# set(PYBIND11_PYTHON_VERSION 3.13.7 CACHE STRING "")

set(PYBIND11_FINDPYTHON ON)
find_package(Python3 REQUIRED COMPONENTS Interpreter Development.Module)

# Fetch PyBind11
include(FetchContent)
FetchContent_Declare(
    pybind11
    URL https://github.com/pybind/pybind11/archive/refs/tags/v3.0.1.tar.gz # Github Release Package
)
FetchContent_MakeAvailable(pybind11)
    
# Create Target
set(PY_MODULE_NAME pio)
pybind11_add_module(${PY_MODULE_NAME} MODULE "Bindings.cpp" "PIO.cpp" "PIO.h")
target_include_directories(${PY_MODULE_NAME} PRIVATE ".")
set_target_properties(${PY_MODULE_NAME} PROPERTIES PREFIX "" SUFFIX ".pyd")

# Copy and paste .pyd file next to script.py
add_custom_command(TARGET ${PY_MODULE_NAME} POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_if_different
        $<TARGET_FILE:${PY_MODULE_NAME}>
        "${CMAKE_CURRENT_SOURCE_DIR}"
    COMMENT "Copying ${PY_MODULE_NAME}.pyd"
)
add_custom_command(TARGET ${PY_MODULE_NAME} POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_if_different
        $<TARGET_FILE:${PY_MODULE_NAME}>
        "${CMAKE_CURRENT_SOURCE_DIR}/${PYTHON_VERSION}"
    COMMENT "Copying ${PY_MODULE_NAME}.pyd"
)
# add stubgen command
# add_custom_command(TARGET ${PY_MODULE_NAME} POST_BUILD
#     COMMAND stubgen -m ${PY_MODULE_NAME} -o "${CMAKE_CURRENT_SOURCE_DIR}"
#     COMMENT "Generating ${PY_MODULE_NAME}.pyi"
# )