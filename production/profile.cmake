set(studio "$ENV{DEVICE_ROOT}/Software")
set(driver "$ENV{CC1101_DIR}")
if(NOT driver)
    set(driver "${studio}/.pio/libdeps/bench/SmartRC-CC1101-Driver-Lib")
endif()
if(NOT EXISTS "${driver}/SmartRC_CC1101.cpp")
    message(FATAL_ERROR "Run pio run -d Software -e bench in TPMS Simulator or set CC1101_DIR")
endif()

idf_component_register(SRCS "${studio}/src/main.cpp" "${studio}/src/settings.cpp"
    "${studio}/src/radio.cpp" "${studio}/src/tpms_frame.cpp" "${driver}/SmartRC_CC1101.cpp"
    INCLUDE_DIRS "." "${driver}" "${CMAKE_CURRENT_BINARY_DIR}")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS
             "${studio}/web/index.html" "${studio}/embed.py")
execute_process(COMMAND "${PYTHON}" "${studio}/embed.py" "${CMAKE_CURRENT_BINARY_DIR}"
                RESULT_VARIABLE result)
if(result)
    message(FATAL_ERROR "Cannot embed Studio page")
endif()
target_compile_definitions(${COMPONENT_LIB} PRIVATE STUDIO_PROD)
