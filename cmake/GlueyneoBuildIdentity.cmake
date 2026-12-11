# SPDX-License-Identifier: MIT

function(glueyneo_resolve_source_identity output)
  # Keep the user's cache input separate from the resolved development value:
  # an automatically detected revision must never become an explicit pin.
  set(requested "${GLUEYNEO_SOURCE_COMMIT}")
  if(NOT requested STREQUAL "")
    string(LENGTH "${requested}" requested_length)
    if(NOT requested_length EQUAL 40 OR NOT requested MATCHES "^[0-9a-f]+$")
      message(FATAL_ERROR
        "GLUEYNEO_SOURCE_COMMIT must be an exact 40-character lowercase hexadecimal commit ID")
    endif()
  endif()

  set(revision "")
  # Git searches ancestors. An extracted archive inside some other repository
  # has no identity relationship with that parent's HEAD. Require this source
  # root's own Git marker, including the file used by linked worktrees.
  if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/.git")
    find_package(Git QUIET)
    if(GIT_FOUND)
      execute_process(COMMAND "${GIT_EXECUTABLE}" rev-parse --show-toplevel
        WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
        RESULT_VARIABLE root_result OUTPUT_VARIABLE git_root
        OUTPUT_STRIP_TRAILING_WHITESPACE ERROR_QUIET)
      file(REAL_PATH "${CMAKE_CURRENT_SOURCE_DIR}" source_root)
      if(root_result EQUAL 0)
        file(REAL_PATH "${git_root}" git_root)
      endif()
      if(root_result EQUAL 0 AND git_root STREQUAL source_root)
        execute_process(COMMAND "${GIT_EXECUTABLE}" rev-parse --absolute-git-dir
          WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
          OUTPUT_VARIABLE git_dir OUTPUT_STRIP_TRAILING_WHITESPACE
          COMMAND_ERROR_IS_FATAL ANY)
        execute_process(COMMAND "${GIT_EXECUTABLE}" rev-parse --git-common-dir
          WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
          OUTPUT_VARIABLE common_dir OUTPUT_STRIP_TRAILING_WHITESPACE
          COMMAND_ERROR_IS_FATAL ANY)
        get_filename_component(common_dir "${common_dir}" ABSOLUTE
          BASE_DIR "${CMAKE_CURRENT_SOURCE_DIR}")

        # Reconfigure before compiling when HEAD or its refs change. The glob
        # checks also notice creation/removal when Git packs or unpacks refs;
        # retaining a now-missing loose ref as a dependency can otherwise leave
        # Ninja repeatedly regenerating. Only existing paths enter the graph.
        file(GLOB_RECURSE git_refs LIST_DIRECTORIES FALSE CONFIGURE_DEPENDS
          "${common_dir}/refs/*")
        file(GLOB git_identity_files LIST_DIRECTORIES FALSE CONFIGURE_DEPENDS
          "${git_dir}/HEAD" "${common_dir}/packed-refs"
          "${CMAKE_CURRENT_SOURCE_DIR}/.git")
        set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS
          ${git_refs} ${git_identity_files})

        execute_process(COMMAND "${GIT_EXECUTABLE}" rev-parse --verify HEAD^{commit}
          WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
          RESULT_VARIABLE revision_result OUTPUT_VARIABLE revision
          OUTPUT_STRIP_TRAILING_WHITESPACE ERROR_QUIET)
        string(LENGTH "${revision}" revision_length)
        if(NOT revision_result EQUAL 0 OR NOT revision_length EQUAL 40 OR
           NOT revision MATCHES "^[0-9a-f]+$")
          set(revision "")
        endif()
      endif()
    endif()
  endif()

  if(NOT requested STREQUAL "")
    if(NOT revision STREQUAL "" AND NOT requested STREQUAL revision)
      message(FATAL_ERROR
        "GLUEYNEO_SOURCE_COMMIT does not match this source checkout's Git HEAD")
    endif()
    set(resolved "${requested}")
  elseif(NOT revision STREQUAL "")
    set(resolved "${revision}")
  else()
    set(resolved "unknown-development")
  endif()
  set(${output} "${resolved}" PARENT_SCOPE)
endfunction()
