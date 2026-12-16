"""Experimental owned-child shutdown policy; no production config change."""
# The diagnostic posts one Escape pulse. Explicitly select the matching policy
# rather than inheriting the pinned frontend's default two-press requirement.
SINGLE_PRESS_QUIT_SETTING = 'quit_press_twice = "false"\n'
