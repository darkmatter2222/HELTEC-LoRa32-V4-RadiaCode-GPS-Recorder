file(GLOB app_sources "${CMAKE_CURRENT_SOURCE_DIR}/*.cpp")
idf_component_register(SRCS ${app_sources} INCLUDE_DIRS "." REQUIRES framework-arduinoespressif32 camm2325__microlink)
