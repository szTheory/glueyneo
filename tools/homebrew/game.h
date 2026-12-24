/* SPDX-License-Identifier: MIT */
#ifndef GLUEYNEO_HOMEBREW_GAME_H
#define GLUEYNEO_HOMEBREW_GAME_H

#include <stddef.h>
#include <stdint.h>

int build_game(uint8_t *program, size_t capacity, uint8_t *fixed,
               size_t entry, uint8_t marker, uint8_t silence, uint8_t tone);

#endif
