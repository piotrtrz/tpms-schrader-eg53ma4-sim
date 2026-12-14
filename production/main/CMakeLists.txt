if("$ENV{PROD_TARGET}" STREQUAL "tpsim")
    set(driver "$ENV{CC1101_DIR}")
    set(studio "${CMAKE_CURRENT_LIST_DIR}/../../bench")
    idf_component_register(SRCS "${studio}/src/main.cpp" "../../src/settings.cpp"
        "../../src/radio.cpp" "../../src/tpms_frame.cpp" "${driver}/SmartRC_CC1101.cpp"
        INCLUDE_DIRS "." "${driver}" "${CMAKE_CURRENT_BINARY_DIR}")
    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS
                 "${studio}/web/index.html" "${studio}/embed.py")
    execute_process(COMMAND "${PYTHON}" "${studio}/embed.py" "${CMAKE_CURRENT_BINARY_DIR}"
                    RESULT_VARIABLE result)
    if(result)
        message(FATAL_ERROR "Cannot embed Studio page")
    endif()
    target_compile_definitions(${COMPONENT_LIB} PRIVATE TPMS_STUDIO_B1 STUDIO_PROD)
elseif("$ENV{PROD_TARGET}" STREQUAL "dpf_a5")
    idf_component_register(SRCS "dpf.cpp" INCLUDE_DIRS "." "$ENV{DPF_ROOT}/Software/DPF_Proace")
    target_compile_definitions(${COMPONENT_LIB} PRIVATE DPF_PROD)
else()
    message(FATAL_ERROR "Unknown product")
endif()
