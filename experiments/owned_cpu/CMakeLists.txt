if(NOT CMAKE_C_COMPILER_ID MATCHES "^(AppleClang|Clang|GNU)$")
  message(FATAL_ERROR "The owned CPU experiment requires a Clang or GNU C compiler")
endif()

set(GLUEYNEO_OWNED_CPU_SANITIZER "NONE" CACHE STRING
    "Owned CPU instrumentation: NONE, ADDRESS_UNDEFINED or THREAD")
set_property(CACHE GLUEYNEO_OWNED_CPU_SANITIZER PROPERTY STRINGS
             NONE ADDRESS_UNDEFINED THREAD)
set(GLUEYNEO_OWNED_CPU_OPTIMIZATION "NONE" CACHE STRING
    "Owned CPU optimization mode: NONE or RELEASE")
set_property(CACHE GLUEYNEO_OWNED_CPU_OPTIMIZATION PROPERTY STRINGS NONE RELEASE)
if(NOT GLUEYNEO_OWNED_CPU_SANITIZER MATCHES "^(NONE|ADDRESS_UNDEFINED|THREAD)$")
  message(FATAL_ERROR "Unknown owned CPU sanitizer mode: ${GLUEYNEO_OWNED_CPU_SANITIZER}")
endif()
if(NOT GLUEYNEO_OWNED_CPU_OPTIMIZATION MATCHES "^(NONE|RELEASE)$")
  message(FATAL_ERROR "Unknown owned CPU optimization mode: ${GLUEYNEO_OWNED_CPU_OPTIMIZATION}")
endif()

set(CMAKE_EXPORT_COMPILE_COMMANDS ON CACHE BOOL
    "Export actual compile commands for the owned CPU source inventory" FORCE)

include(CheckCCompilerFlag)
include(CheckLinkerFlag)
set(OWNED_CPU_SANITIZER_FLAGS "")
if(GLUEYNEO_OWNED_CPU_SANITIZER STREQUAL "ADDRESS_UNDEFINED")
  set(CMAKE_REQUIRED_LINK_OPTIONS "-fsanitize=address,undefined")
  check_c_compiler_flag("-fsanitize=address,undefined" OWNED_CPU_HAS_ASAN_UBSAN_COMPILE)
  unset(CMAKE_REQUIRED_LINK_OPTIONS)
  check_linker_flag(C "-fsanitize=address,undefined" OWNED_CPU_HAS_ASAN_UBSAN_LINK)
  if(NOT OWNED_CPU_HAS_ASAN_UBSAN_COMPILE OR NOT OWNED_CPU_HAS_ASAN_UBSAN_LINK)
    message(FATAL_ERROR "The selected compiler/linker cannot provide required ASan+UBSan instrumentation")
  endif()
  set(OWNED_CPU_SANITIZER_FLAGS -fsanitize=address,undefined -fno-omit-frame-pointer -fno-sanitize-recover=all)
elseif(GLUEYNEO_OWNED_CPU_SANITIZER STREQUAL "THREAD")
  set(CMAKE_REQUIRED_LINK_OPTIONS "-fsanitize=thread")
  check_c_compiler_flag("-fsanitize=thread" OWNED_CPU_HAS_TSAN_COMPILE)
  unset(CMAKE_REQUIRED_LINK_OPTIONS)
  check_linker_flag(C "-fsanitize=thread" OWNED_CPU_HAS_TSAN_LINK)
  if(NOT OWNED_CPU_HAS_TSAN_COMPILE OR NOT OWNED_CPU_HAS_TSAN_LINK)
    message(FATAL_ERROR "The selected compiler/linker cannot provide required ThreadSanitizer instrumentation")
  endif()
  set(OWNED_CPU_SANITIZER_FLAGS -fsanitize=thread -fno-omit-frame-pointer -fno-sanitize-recover=all)
endif()

set(OWNED_CPU_OPTIMIZATION_FLAGS "")
if(GLUEYNEO_OWNED_CPU_OPTIMIZATION STREQUAL "NONE")
  set(OWNED_CPU_OPTIMIZATION_FLAGS -O0)
else()
  set(OWNED_CPU_OPTIMIZATION_FLAGS -O2)
endif()

add_library(owned_cpu STATIC cpu.c)
target_include_directories(owned_cpu PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_definitions(owned_cpu PRIVATE OWNED_CPU_TEST_HOOKS=1)

add_library(owned_cpu_unity STATIC ../../third_party/unity/src/unity.c)
target_include_directories(owned_cpu_unity PUBLIC ../../third_party/unity/src)

add_executable(owned_cpu_diagnostic
  ../../tests/owned_cpu/test_diagnostic.c
  ../../tests/cpu/guest_fixture.c)
target_include_directories(owned_cpu_diagnostic PRIVATE ../../tests/cpu)
target_link_libraries(owned_cpu_diagnostic PRIVATE owned_cpu owned_cpu_unity)

add_executable(owned_cpu_semantics ../../tests/owned_cpu/test_semantics.c)
target_link_libraries(owned_cpu_semantics PRIVATE owned_cpu owned_cpu_unity)
target_compile_definitions(owned_cpu_semantics PRIVATE OWNED_CPU_TEST_HOOKS=1)

add_executable(owned_cpu_timing ../../tests/owned_cpu/test_timing.c)
target_link_libraries(owned_cpu_timing PRIVATE owned_cpu owned_cpu_unity)
target_compile_definitions(owned_cpu_timing PRIVATE OWNED_CPU_TEST_HOOKS=1)

find_package(Threads REQUIRED)
add_executable(owned_cpu_isolation
  ../../tests/owned_cpu/test_isolation.c
  ../../tests/cpu/guest_fixture.c)
target_include_directories(owned_cpu_isolation PRIVATE
  ${PROJECT_SOURCE_DIR}/tests/owned_cpu ${PROJECT_SOURCE_DIR}/tests/cpu)
target_link_libraries(owned_cpu_isolation PRIVATE owned_cpu owned_cpu_unity Threads::Threads)

add_executable(owned_cpu_cold
  ../../tests/owned_cpu/test_cold.c
  ../../tests/cpu/guest_fixture.c)
target_include_directories(owned_cpu_cold PRIVATE
  ${PROJECT_SOURCE_DIR}/tests/owned_cpu ${PROJECT_SOURCE_DIR}/tests/cpu)
target_link_libraries(owned_cpu_cold PRIVATE owned_cpu owned_cpu_unity Threads::Threads)

add_executable(owned_cpu_faults
  ../../tests/owned_cpu/test_faults.c
  ../../tests/cpu/guest_fixture.c)
target_include_directories(owned_cpu_faults PRIVATE
  ${PROJECT_SOURCE_DIR}/tests/owned_cpu ${PROJECT_SOURCE_DIR}/tests/cpu)
target_link_libraries(owned_cpu_faults PRIVATE owned_cpu owned_cpu_unity)
target_compile_definitions(owned_cpu_faults PRIVATE OWNED_CPU_TEST_HOOKS=1)

add_executable(owned_cpu_state ../../tests/owned_cpu/test_state.c)
target_link_libraries(owned_cpu_state PRIVATE owned_cpu owned_cpu_unity)
target_compile_definitions(owned_cpu_state PRIVATE OWNED_CPU_TEST_HOOKS=1)

add_executable(owned_cpu_families ../../tests/owned_cpu/test_families.c)
target_link_libraries(owned_cpu_families PRIVATE owned_cpu owned_cpu_unity)
target_compile_definitions(owned_cpu_families PRIVATE OWNED_CPU_TEST_HOOKS=1
  OWNED_CPU_SOURCE_PATH="${CMAKE_CURRENT_SOURCE_DIR}/cpu.c")

# Test-only SingleStepTests comparison runner. It links only the owned-CPU test
# library and Unity; no fixture byte or comparison object enters the runtime.
add_executable(owned_cpu_singlestep ../../tests/owned_cpu/singlestep_runner.c)
target_link_libraries(owned_cpu_singlestep PRIVATE owned_cpu owned_cpu_unity)
target_compile_definitions(owned_cpu_singlestep PRIVATE OWNED_CPU_TEST_HOOKS=1)

# Test-only Musashi differential. It compiles its own copies of the owned CPU,
# the Musashi adapter and the pinned Musashi core, and deliberately does not
# inherit OWNED_CPU_SANITIZER_FLAGS or any preset sanitizer flag. No Musashi
# object, symbol or header enters the owned runtime, the installed SDK or a
# release artifact.
#
# The experimental Musashi tree is intentionally absent from the release source
# archive (the candidate was not admitted), so guard the target on its exact
# sources. A shipped archive must still configure with this experiment ON; the
# full checkout keeps the target and its inventory/differential gates because
# third_party/musashi is present there.
set(OWNED_CPU_MUSASHI_ROOT "${PROJECT_SOURCE_DIR}/third_party/musashi")
if(EXISTS "${OWNED_CPU_MUSASHI_ROOT}/m68kcpu.c"
   AND EXISTS "${OWNED_CPU_MUSASHI_ROOT}/m68kops.c")
  set(OWNED_CPU_MUSASHI_DIFFERENTIAL_AVAILABLE ON)
else()
  set(OWNED_CPU_MUSASHI_DIFFERENTIAL_AVAILABLE OFF)
  message(STATUS
    "owned CPU: Musashi differential disabled (third_party/musashi is not present)")
endif()

if(OWNED_CPU_MUSASHI_DIFFERENTIAL_AVAILABLE)
  add_executable(owned_cpu_musashi_differential
    ../../tests/owned_cpu/musashi_differential.c
    cpu.c
    ../cpu/cpu_adapter.c
    ../../third_party/musashi/m68kcpu.c
    ../../third_party/musashi/m68kops.c)
  target_include_directories(owned_cpu_musashi_differential PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}
    ${CMAKE_CURRENT_SOURCE_DIR}/../cpu
    ${PROJECT_SOURCE_DIR}/third_party/musashi)
  target_compile_definitions(owned_cpu_musashi_differential PRIVATE
    OWNED_CPU_TEST_HOOKS=1)
  set_target_properties(owned_cpu_musashi_differential PROPERTIES
    C_STANDARD 17
    C_STANDARD_REQUIRED YES
    C_EXTENSIONS NO)
  target_compile_options(owned_cpu_musashi_differential PRIVATE
    ${OWNED_CPU_OPTIMIZATION_FLAGS})
  set_source_files_properties(../../tests/owned_cpu/musashi_differential.c
    PROPERTIES COMPILE_OPTIONS "-Wall;-Wextra;-Werror")
endif()

find_package(Python3 REQUIRED COMPONENTS Interpreter)
add_test(NAME owned_cpu_negative
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/owned_cpu/negative.py
          $<TARGET_FILE:owned_cpu_diagnostic> --state $<TARGET_FILE:owned_cpu_state>)
add_test(NAME owned_cpu_isolation_negative
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/owned_cpu/negative.py
          --isolation $<TARGET_FILE:owned_cpu_isolation>)

set(OWNED_CPU_TARGETS owned_cpu owned_cpu_unity owned_cpu_diagnostic
    owned_cpu_semantics owned_cpu_timing owned_cpu_isolation owned_cpu_cold
    owned_cpu_faults owned_cpu_state owned_cpu_families owned_cpu_singlestep)
foreach(target IN LISTS OWNED_CPU_TARGETS)
  set_target_properties(${target} PROPERTIES
    C_STANDARD 17
    C_STANDARD_REQUIRED YES
    C_EXTENSIONS NO)
  target_compile_options(${target} PRIVATE -Wall -Wextra -Werror
    ${OWNED_CPU_OPTIMIZATION_FLAGS} ${OWNED_CPU_SANITIZER_FLAGS})
endforeach()

foreach(target owned_cpu_diagnostic owned_cpu_semantics owned_cpu_timing
               owned_cpu_isolation owned_cpu_cold owned_cpu_faults owned_cpu_state
               owned_cpu_families owned_cpu_singlestep)
  target_link_options(${target} PRIVATE ${OWNED_CPU_SANITIZER_FLAGS})
endforeach()

add_test(NAME owned_cpu_diagnostic COMMAND owned_cpu_diagnostic)
set_tests_properties(owned_cpu_diagnostic PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_semantics COMMAND owned_cpu_semantics)
set_tests_properties(owned_cpu_semantics PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_suba_long_data_register_to_address_register
  COMMAND owned_cpu_semantics --test
          suba_long_data_register_to_address_register_covers_all_pairs_in_8_cycles)
set_tests_properties(owned_cpu_suba_long_data_register_to_address_register PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_suba_word_data_register_to_address_register
  COMMAND owned_cpu_semantics --test
          suba_word_data_register_to_address_register_sign_extends_in_8_cycles)
set_tests_properties(owned_cpu_suba_word_data_register_to_address_register PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_suba_word_direct_neighbors
  COMMAND owned_cpu_semantics --test
          suba_word_data_register_neighbors_stay_unsupported)
set_tests_properties(owned_cpu_suba_word_direct_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_move_word_an_to_indirect
  COMMAND owned_cpu_semantics --test
          move_word_address_register_to_address_indirect_covers_all_pairs_in_8_cycles)
set_tests_properties(owned_cpu_move_word_an_to_indirect PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_move_word_an_to_indirect_odd
  COMMAND owned_cpu_semantics --test
          move_word_address_register_to_address_indirect_odd_destination_enters_vector_three)
set_tests_properties(owned_cpu_move_word_an_to_indirect_odd PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_move_word_an_to_memory_neighbors
  COMMAND owned_cpu_semantics --test
          move_word_address_register_unadmitted_destination_eas_stay_unsupported)
set_tests_properties(owned_cpu_move_word_an_to_memory_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_move_dn_to_sr_supervisor
  COMMAND owned_cpu_semantics --test
          move_data_register_to_status_register_loads_all_dn_in_supervisor_mode)
set_tests_properties(owned_cpu_move_dn_to_sr_supervisor PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_move_dn_to_sr_privilege
  COMMAND owned_cpu_semantics --test
          move_data_register_to_status_register_user_mode_raises_vector_eight)
set_tests_properties(owned_cpu_move_dn_to_sr_privilege PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_suba_long_direct_neighbors
  COMMAND owned_cpu_semantics --test
          suba_long_displacement_neighbors_stay_unsupported)
set_tests_properties(owned_cpu_suba_long_direct_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_ori_long_immediate_to_data_register
  COMMAND owned_cpu_semantics --test
          ori_long_immediate_to_data_register_ors_all_destinations_in_16_cycles)
set_tests_properties(owned_cpu_ori_long_immediate_to_data_register PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_ori_long_immediate_neighbors
  COMMAND owned_cpu_semantics --test
          ori_long_immediate_neighbors_stay_unsupported)
set_tests_properties(owned_cpu_ori_long_immediate_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_ori_long_immediate_counter_overflow
  COMMAND owned_cpu_semantics --test
          ori_long_immediate_counter_overflow_follows_both_extension_words)
set_tests_properties(owned_cpu_ori_long_immediate_counter_overflow PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_ori_long_immediate_extension_fault
  COMMAND owned_cpu_semantics --test
          ori_long_immediate_extension_fault_is_atomic)
set_tests_properties(owned_cpu_ori_long_immediate_extension_fault PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_eori_long_immediate_to_data_register
  COMMAND owned_cpu_semantics --test
          eori_long_immediate_to_data_register_xors_all_destinations_in_16_cycles)
set_tests_properties(owned_cpu_eori_long_immediate_to_data_register PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_eori_long_immediate_neighbors
  COMMAND owned_cpu_semantics --test
          eori_long_immediate_neighbors_stay_unsupported)
set_tests_properties(owned_cpu_eori_long_immediate_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_eori_long_immediate_counter_overflow
  COMMAND owned_cpu_semantics --test
          eori_long_immediate_counter_overflow_follows_both_extension_words)
set_tests_properties(owned_cpu_eori_long_immediate_counter_overflow PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_eori_long_immediate_extension_fault
  COMMAND owned_cpu_semantics --test
          eori_long_immediate_extension_fault_is_atomic)
set_tests_properties(owned_cpu_eori_long_immediate_extension_fault PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_cmp_byte_pc_indexed_source
  COMMAND owned_cpu_semantics --test
          cmp_byte_pc_indexed_source_to_data_register_uses_14_cycles)
set_tests_properties(owned_cpu_cmp_byte_pc_indexed_source PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_cmp_byte_pc_indexed_neighbors
  COMMAND owned_cpu_semantics --test
          cmp_byte_pc_indexed_source_neighbors_stay_unsupported)
set_tests_properties(owned_cpu_cmp_byte_pc_indexed_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_cmp_byte_pc_indexed_boundaries
  COMMAND owned_cpu_semantics --test
          cmp_byte_pc_indexed_source_boundaries_are_atomic)
set_tests_properties(owned_cpu_cmp_byte_pc_indexed_boundaries PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_or_word_pc_indexed_source
  COMMAND owned_cpu_semantics --test
          or_word_pc_indexed_source_to_data_register_ors_in_14_cycles)
set_tests_properties(owned_cpu_or_word_pc_indexed_source PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_or_word_pc_indexed_neighbors
  COMMAND owned_cpu_semantics --test
          or_word_pc_indexed_source_neighbors_stay_unsupported)
set_tests_properties(owned_cpu_or_word_pc_indexed_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_or_word_pc_indexed_odd_source
  COMMAND owned_cpu_semantics --test
          or_word_pc_indexed_odd_source_takes_vector_three)
set_tests_properties(owned_cpu_or_word_pc_indexed_odd_source PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_or_word_pc_indexed_extension_fault
  COMMAND owned_cpu_semantics --test
          or_word_pc_indexed_extension_fault_and_preflight_are_atomic)
set_tests_properties(owned_cpu_or_word_pc_indexed_extension_fault PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_move_word_pc_indexed_to_absolute_long
  COMMAND owned_cpu_semantics --test
          move_word_pc_indexed_source_to_absolute_long_uses_26_cycles)
set_tests_properties(owned_cpu_move_word_pc_indexed_to_absolute_long PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_move_word_pc_indexed_to_absolute_long_neighbors
  COMMAND owned_cpu_semantics --test
          move_word_pc_indexed_source_to_absolute_long_neighbors_stay_unsupported)
set_tests_properties(owned_cpu_move_word_pc_indexed_to_absolute_long_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_move_word_pc_indexed_to_absolute_long_odd_source
  COMMAND owned_cpu_semantics --test
          move_word_pc_indexed_source_to_absolute_long_odd_source_takes_vector_three)
set_tests_properties(owned_cpu_move_word_pc_indexed_to_absolute_long_odd_source PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_move_word_pc_indexed_to_absolute_long_odd_destination
  COMMAND owned_cpu_semantics --test
          move_word_pc_indexed_source_to_absolute_long_odd_destination_takes_vector_three)
set_tests_properties(owned_cpu_move_word_pc_indexed_to_absolute_long_odd_destination PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_move_word_pc_indexed_to_absolute_long_extension_fault
  COMMAND owned_cpu_semantics --test
          move_word_pc_indexed_source_to_absolute_long_extension_fault_and_preflight_are_atomic)
set_tests_properties(owned_cpu_move_word_pc_indexed_to_absolute_long_extension_fault PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_lsr_word_register_count
  COMMAND owned_cpu_semantics --test
          lsr_word_register_count_covers_all_pairs_and_boundaries)
set_tests_properties(owned_cpu_lsr_word_register_count PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_lsr_word_register_count_neighbors
  COMMAND owned_cpu_semantics --test
          lsr_word_register_count_neighbors_stay_unsupported)
set_tests_properties(owned_cpu_lsr_word_register_count_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_roxr_word_immediate_count
  COMMAND owned_cpu_semantics --test
          roxr_word_immediate_count_shifts_through_extend_in_6_plus_2n_cycles)
set_tests_properties(owned_cpu_roxr_word_immediate_count PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_roxr_word_immediate_neighbors
  COMMAND owned_cpu_semantics --test
          roxr_word_immediate_neighbors_stay_unsupported)
set_tests_properties(owned_cpu_roxr_word_immediate_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_asl_byte_immediate_count
  COMMAND owned_cpu_semantics --test
          asl_byte_immediate_count_shifts_in_6_plus_2n_cycles)
set_tests_properties(owned_cpu_asl_byte_immediate_count PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_asl_byte_immediate_neighbors
  COMMAND owned_cpu_semantics --test
          asl_byte_immediate_neighbors_stay_unsupported)
set_tests_properties(owned_cpu_asl_byte_immediate_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_add_byte_pc_indexed_source
  COMMAND owned_cpu_semantics --test
          add_byte_pc_indexed_source_to_data_register_loads_in_14_cycles)
set_tests_properties(owned_cpu_add_byte_pc_indexed_source PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_add_byte_pc_indexed_source_neighbors
  COMMAND owned_cpu_semantics --test
          add_byte_pc_indexed_source_neighbors_stay_unsupported)
set_tests_properties(owned_cpu_add_byte_pc_indexed_source_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_lea_pc_indexed_brief
  COMMAND owned_cpu_semantics --test
          lea_pc_indexed_brief_to_address_register_uses_12_cycles)
set_tests_properties(owned_cpu_lea_pc_indexed_brief PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_lea_pc_indexed_full_extensions
  COMMAND owned_cpu_semantics --test
          lea_pc_indexed_full_extensions_stay_unsupported)
set_tests_properties(owned_cpu_lea_pc_indexed_full_extensions PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_btst_static_address_indirect
  COMMAND owned_cpu_semantics --test
          btst_static_immediate_address_indirect_tests_byte_for_all_bases)
set_tests_properties(owned_cpu_btst_static_address_indirect PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_btst_static_address_indirect_neighbors
  COMMAND owned_cpu_semantics --test
          btst_static_address_indirect_neighbors_stay_unsupported)
set_tests_properties(owned_cpu_btst_static_address_indirect_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_btst_static_indexed
  COMMAND owned_cpu_semantics --test
          btst_static_immediate_indexed_tests_byte_for_base_and_index_forms)
set_tests_properties(owned_cpu_btst_static_indexed PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_neg_long_displacement
  COMMAND owned_cpu_semantics --test neg_long_displacement_a6_uses_24_cycles)
set_tests_properties(owned_cpu_neg_long_displacement PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_neg_memory_matrix
  COMMAND owned_cpu_semantics --test neg_memory_byte_word_long_covers_all_data_alterable_eas)
set_tests_properties(owned_cpu_neg_memory_matrix PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_neg_memory_neighbors
  COMMAND owned_cpu_semantics --test neg_memory_invalid_size_and_eas_stay_unsupported)
set_tests_properties(owned_cpu_neg_memory_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_neg_word_alignment
  COMMAND owned_cpu_semantics --test neg_word_address_indirect_odd_address_enters_vector_three)
set_tests_properties(owned_cpu_neg_word_alignment PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_neg_memory_fault_boundaries
  COMMAND owned_cpu_semantics --test neg_memory_faults_and_counter_preflight_keep_boundaries)
set_tests_properties(owned_cpu_neg_memory_fault_boundaries PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_cmp_word_an_to_dn
  COMMAND owned_cpu_semantics --test
          cmp_word_address_register_to_data_register_compares_all_pairs_in_4_cycles)
set_tests_properties(owned_cpu_cmp_word_an_to_dn PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_cmp_long_an_to_dn
  COMMAND owned_cpu_semantics --test
          cmp_long_address_register_to_data_register_compares_all_pairs_in_6_cycles)
set_tests_properties(owned_cpu_cmp_long_an_to_dn PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
add_test(NAME owned_cpu_cmp_an_direct_neighbors
  COMMAND owned_cpu_semantics --test cmp_an_direct_neighbors_stay_unsupported)
set_tests_properties(owned_cpu_cmp_an_direct_neighbors PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 30)
set_tests_properties(owned_cpu_negative PROPERTIES
  LABELS "owned-cpu;owned-diagnostic-control"
  TIMEOUT 30)
add_test(NAME owned_cpu_timing COMMAND owned_cpu_timing)
set_tests_properties(owned_cpu_timing PROPERTIES
  LABELS "owned-cpu;owned-timing"
  TIMEOUT 30)
add_test(NAME owned_cpu_timing_negative
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/owned_cpu/negative_timing.py
          $<TARGET_FILE:owned_cpu_timing>)
set_tests_properties(owned_cpu_timing_negative PROPERTIES
  LABELS "owned-cpu;owned-timing-control"
  TIMEOUT 30)
add_test(NAME owned_cpu_unsupported_negative
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/owned_cpu/negative_timing.py
          --unsupported $<TARGET_FILE:owned_cpu_timing>)
set_tests_properties(owned_cpu_unsupported_negative PROPERTIES
  LABELS "owned-cpu;owned-timing-control"
  TIMEOUT 30)
add_test(NAME owned_cpu_isolation COMMAND owned_cpu_isolation)
set_tests_properties(owned_cpu_isolation PROPERTIES
  LABELS "owned-cpu;owned-safety"
  TIMEOUT 30)
set_tests_properties(owned_cpu_isolation_negative PROPERTIES
  LABELS "owned-cpu;owned-safety;owned-safety-control"
  TIMEOUT 30)
add_test(NAME owned_cpu_cold
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/owned_cpu/cold.py
          $<TARGET_FILE:owned_cpu_cold>)
set_tests_properties(owned_cpu_cold PROPERTIES
  LABELS "owned-cpu;owned-safety"
  TIMEOUT 30)
add_test(NAME owned_cpu_faults COMMAND owned_cpu_faults)
set_tests_properties(owned_cpu_faults PROPERTIES
  LABELS "owned-cpu;owned-safety"
  TIMEOUT 30)
add_test(NAME owned_cpu_state COMMAND owned_cpu_state)
set_tests_properties(owned_cpu_state PROPERTIES
  LABELS "owned-cpu;owned-state"
  TIMEOUT 30)
add_test(NAME owned_cpu_families COMMAND owned_cpu_families)
set_tests_properties(owned_cpu_families PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 120)
add_test(NAME owned_cpu_family_move_pc_indexed
  COMMAND owned_cpu_families --family-move-pc-indexed)
set_tests_properties(owned_cpu_family_move_pc_indexed PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 120)
add_test(NAME owned_cpu_family_test_byte
  COMMAND owned_cpu_families --family-test-byte)
set_tests_properties(owned_cpu_family_test_byte PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 120)
add_test(NAME owned_cpu_family_clear_byte
  COMMAND owned_cpu_families --family-clear-byte)
set_tests_properties(owned_cpu_family_clear_byte PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 120)
add_test(NAME owned_cpu_family_bit_static
  COMMAND owned_cpu_families --family-bit-static)
set_tests_properties(owned_cpu_family_bit_static PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 120)
add_test(NAME owned_cpu_family_move_word_an_memory
  COMMAND owned_cpu_families --family-move-word-an-memory)
set_tests_properties(owned_cpu_family_move_word_an_memory PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 120)
add_test(NAME owned_cpu_family_negative
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/owned_cpu/negative_families.py
          $<TARGET_FILE:owned_cpu_families>)
set_tests_properties(owned_cpu_family_negative PROPERTIES
  LABELS "owned-cpu;owned-diagnostic-control"
  TIMEOUT 60)
add_test(NAME owned_cpu_family_matrix
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tools/owned_cpu/family_matrix.py
          check --build-dir ${CMAKE_BINARY_DIR}
          --baseline ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/opcode-classification-v1.txt)
set_tests_properties(owned_cpu_family_matrix PROPERTIES
  LABELS "owned-cpu"
  TIMEOUT 120)
add_test(NAME owned_cpu_family_docs
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/owned_cpu/test_families.py
          --families $<TARGET_FILE:owned_cpu_families>
          --build-dir ${CMAKE_BINARY_DIR}
          --baseline ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/opcode-classification-v1.txt
          --oracle ${PROJECT_SOURCE_DIR}/tests/owned_cpu/ORACLE.md
          --source ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/cpu.c)
set_tests_properties(owned_cpu_family_docs PROPERTIES
  LABELS "owned-cpu"
  TIMEOUT 180)
add_test(NAME owned_cpu_timing_citations
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tools/owned_cpu/timing_citations.py
          check
          --oracle ${PROJECT_SOURCE_DIR}/tests/owned_cpu/ORACLE.md
          --subset ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/SUBSET.md
          --exclusions ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/timing-citation-exclusions.json)
set_tests_properties(owned_cpu_timing_citations PROPERTIES
  LABELS "owned-cpu;owned-evidence"
  TIMEOUT 60)
add_test(NAME owned_cpu_timing_citations_controls
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tools/owned_cpu/timing_citations.py
          --self-test)
set_tests_properties(owned_cpu_timing_citations_controls PROPERTIES
  LABELS "owned-cpu;owned-evidence-control"
  TIMEOUT 120)
add_test(NAME owned_cpu_preservation_gate
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tools/owned_cpu/preservation_gate.py
          check
          --build-dir ${CMAKE_BINARY_DIR}
          --receipt ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/preservation-gate-26.json
          --subset ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/SUBSET.md
          --oracle ${PROJECT_SOURCE_DIR}/tests/owned_cpu/ORACLE.md
          --baseline ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/opcode-classification-v1.txt
          --delta ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/opcode-classification-delta-25-02.txt
          --delta ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/opcode-classification-delta-25-03.txt
          --delta ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/opcode-classification-delta-25-04.txt
          --delta ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/opcode-classification-delta-25-05.txt
          --delta ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/opcode-classification-delta-25-06.txt
          --delta ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/opcode-classification-delta-25-09.txt)
set_tests_properties(owned_cpu_preservation_gate PROPERTIES
  LABELS "owned-cpu;owned-evidence"
  TIMEOUT 120)
add_test(NAME owned_cpu_preservation_gate_controls
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tools/owned_cpu/preservation_gate.py
          --self-test)
set_tests_properties(owned_cpu_preservation_gate_controls PROPERTIES
  LABELS "owned-cpu;owned-evidence-control"
  TIMEOUT 180)
add_test(NAME owned_cpu_ordering_matrix
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tools/owned_cpu/ordering_matrix.py
          check
          --matrix ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/ordering-matrix-26.json
          --build-dir ${CMAKE_BINARY_DIR}
          --oracle ${PROJECT_SOURCE_DIR}/tests/owned_cpu/ORACLE.md
          --subset ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/SUBSET.md)
# The tool allows 180 seconds per owning executable and runs up to three of
# them, so the case budget must exceed that worst case instead of pre-empting
# the tool's own named timeout finding.
set_tests_properties(owned_cpu_ordering_matrix PROPERTIES
  LABELS "owned-cpu;owned-evidence"
  TIMEOUT 720)
add_test(NAME owned_cpu_ordering_matrix_controls
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tools/owned_cpu/ordering_matrix.py
          --self-test)
set_tests_properties(owned_cpu_ordering_matrix_controls PROPERTIES
  LABELS "owned-cpu;owned-evidence-control"
  TIMEOUT 120)
add_test(NAME owned_cpu_state_gate
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tools/owned_cpu/state_gate.py
          check
          --build-dir ${CMAKE_BINARY_DIR}
          --receipt ${PROJECT_SOURCE_DIR}/experiments/owned_cpu/state-continuity-26.json)
# The check re-runs all 22 bound suites in a discarded JUnit report, so the
# case budget must cover the whole named-suite run with headroom for a slow
# runner rather than only the receipt comparison.
set_tests_properties(owned_cpu_state_gate PROPERTIES
  LABELS "owned-cpu;owned-evidence"
  TIMEOUT 900)
add_test(NAME owned_cpu_state_gate_controls
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tools/owned_cpu/state_gate.py
          --self-test)
set_tests_properties(owned_cpu_state_gate_controls PROPERTIES
  LABELS "owned-cpu;owned-evidence-control"
  TIMEOUT 120)
add_test(NAME owned_cpu_inventory
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/owned_cpu/test_inventory.py)
set_tests_properties(owned_cpu_inventory PROPERTIES
  LABELS "owned-cpu;owned-safety"
  TIMEOUT 30)
add_test(NAME owned_cpu_inventory_check
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tools/owned_cpu/inventory.py
          check --build-dir ${CMAKE_BINARY_DIR})
set_tests_properties(owned_cpu_inventory_check PROPERTIES
  LABELS "owned-cpu;owned-safety"
  TIMEOUT 30)
add_test(NAME owned_cpu_singlestep
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tools/owned_cpu/singlestep.py
          --runner $<TARGET_FILE:owned_cpu_singlestep>
          --fixture-dir ${PROJECT_SOURCE_DIR}/third_party/singlestep-m68000/v1
          --exclusions ${PROJECT_SOURCE_DIR}/tests/owned_cpu/singlestep_exclusions.json)
set_tests_properties(owned_cpu_singlestep PROPERTIES
  LABELS "owned-cpu;owned-diagnostic"
  TIMEOUT 180)
add_test(NAME owned_cpu_singlestep_controls
  COMMAND ${CMAKE_COMMAND} -E env
          OWNED_CPU_SINGLESTEP_RUNNER=$<TARGET_FILE:owned_cpu_singlestep>
          ${Python3_EXECUTABLE} -m unittest tests.owned_cpu.test_singlestep -v)
set_tests_properties(owned_cpu_singlestep_controls PROPERTIES
  LABELS "owned-cpu;owned-diagnostic-control"
  WORKING_DIRECTORY ${PROJECT_SOURCE_DIR}
  TIMEOUT 180)
if(OWNED_CPU_MUSASHI_DIFFERENTIAL_AVAILABLE)
  add_test(NAME owned_cpu_musashi_differential
    COMMAND owned_cpu_musashi_differential
            --exclusions
            ${PROJECT_SOURCE_DIR}/tests/owned_cpu/musashi_differential_exclusions.json)
  set_tests_properties(owned_cpu_musashi_differential PROPERTIES
    LABELS "owned-cpu;owned-diagnostic"
    TIMEOUT 120)
  add_test(NAME owned_cpu_musashi_differential_controls
    COMMAND ${CMAKE_COMMAND} -E env
            OWNED_CPU_MUSASHI_DIFFERENTIAL=$<TARGET_FILE:owned_cpu_musashi_differential>
            ${Python3_EXECUTABLE} -m unittest tests.owned_cpu.test_differential -v)
  set_tests_properties(owned_cpu_musashi_differential_controls PROPERTIES
    LABELS "owned-cpu;owned-diagnostic-control"
    WORKING_DIRECTORY ${PROJECT_SOURCE_DIR}
    TIMEOUT 180)
  add_test(NAME owned_cpu_differential_audit
    COMMAND ${Python3_EXECUTABLE}
            ${PROJECT_SOURCE_DIR}/tools/owned_cpu/differential_audit.py
            --build-dir ${CMAKE_BINARY_DIR} --nm "${CMAKE_NM}")
  set_tests_properties(owned_cpu_differential_audit PROPERTIES
    LABELS "owned-cpu;owned-diagnostic"
    TIMEOUT 120
    SKIP_RETURN_CODE 77)
endif()
add_test(NAME owned_cpu_differential_audit_controls
  COMMAND ${Python3_EXECUTABLE}
          ${PROJECT_SOURCE_DIR}/tools/owned_cpu/differential_audit.py
          --self-test)
set_tests_properties(owned_cpu_differential_audit_controls PROPERTIES
  LABELS "owned-cpu;owned-diagnostic-control"
  TIMEOUT 120)
