cmake_minimum_required(VERSION 3.20)
project(GlueyneoParentMSXStateFixture LANGUAGES C CXX)

set(GLUEYNEO_SOURCE_DIR "" CACHE PATH "Checkout of the pinned parent revision")
set(GLUEYNEO_PARENT_REVISION
    "ae4a3f98746fee9c6942235cd44a5762939f840e" CACHE STRING
    "Exact parent source revision used to create the compatibility fixture")
if(NOT EXISTS "${GLUEYNEO_SOURCE_DIR}/CMakeLists.txt")
  message(FATAL_ERROR "Set GLUEYNEO_SOURCE_DIR to a Glueyneo source checkout")
endif()
if(NOT GLUEYNEO_PARENT_REVISION STREQUAL
       "ae4a3f98746fee9c6942235cd44a5762939f840e")
  message(FATAL_ERROR "This fixture is pinned to its recorded parent revision")
endif()

set(GLUEYNEO_BUILD_TESTS ON CACHE BOOL "Build the test runtime" FORCE)
set(GLUEYNEO_YM2610_ADMISSION OFF CACHE BOOL "Skip unrelated admission tests" FORCE)
set(GLUEYNEO_SOURCE_COMMIT "${GLUEYNEO_PARENT_REVISION}" CACHE STRING
    "Source identity embedded in the parent runtime" FORCE)
add_subdirectory("${GLUEYNEO_SOURCE_DIR}" glueyneo-parent)

add_executable(parent_msx_state_fixture
  generate_parent_msx_state.c
  "${GLUEYNEO_SOURCE_DIR}/tests/fixture/public_sound_guest.c")
target_include_directories(parent_msx_state_fixture PRIVATE
  "${GLUEYNEO_SOURCE_DIR}/include"
  "${GLUEYNEO_SOURCE_DIR}/src"
  "${GLUEYNEO_SOURCE_DIR}/tests/sdk"
  "${GLUEYNEO_SOURCE_DIR}/tests/fixture"
  "${GLUEYNEO_SOURCE_DIR}/third_party/unity/src"
  "${GLUEYNEO_SOURCE_DIR}/third_party/chips")
target_compile_features(parent_msx_state_fixture PRIVATE c_std_17)
target_compile_definitions(parent_msx_state_fixture PRIVATE
  GLUEYNEO_SDK_TEST_HOOKS)
set_target_properties(parent_msx_state_fixture PROPERTIES
  C_STANDARD 17 C_STANDARD_REQUIRED YES C_EXTENSIONS NO)
target_link_libraries(parent_msx_state_fixture PRIVATE glueyneo_test)
if(NOT MSVC)
  target_compile_options(parent_msx_state_fixture PRIVATE -Wno-unused-function)
endif()
