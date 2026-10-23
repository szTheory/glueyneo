# Deferred Items

- The `sdk-debug` rebuild used by the preserved GNFX rights check emitted 16
  Clang `-Wunused-parameter` warnings from vendored `third_party/ymfm` headers
  and implementation. The build and checker passed. These warnings predate and
  are unrelated to Plan07-02; no vendored code was changed.
