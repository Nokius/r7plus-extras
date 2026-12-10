/* tlspad: reserve the start of the glibc static TLS block on aarch64.
 *
 * Android 7 bionic code loaded through libhybris (libEGL, Adreno blobs)
 * writes its TLS slots (errno, OPENGL_API, OPENGL, ...) relative to
 * tpidr_el0, i.e. at tp+16 ... tp+72. On glibc that is the start of the
 * static TLS block, where Qt keeps per-thread data, so lipstick and every
 * Qt app crash (QObject::event / moveToThread) once EGL is loaded.
 *
 * Loaded first via /etc/ld.so.preload, this 256-byte initial-exec TLS
 * variable takes that space so bionic overwrites only the padding.
 *
 * From kopebax/sailfishos-nubia-nx591j extras/src/tlspad.c (BSD-3-Clause),
 * comment translated.
 */
__attribute__((tls_model("initial-exec"), used, aligned(16)))
__thread char hybris_bionic_tls_pad[256];

char *hybris_bionic_tls_pad_addr(void) { return hybris_bionic_tls_pad; }
