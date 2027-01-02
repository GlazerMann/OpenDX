Set DX_LOCAL_ALLOC_LIMIT before starting the program. The per-request limit
defaults to 536870912 bytes (512 MiB). Use 0 to disable it or specify a
larger byte count for large scientific arrays. Unsigned decimal, leading-zero
octal and 0x hexadecimal values are accepted. Invalid or overflowing values
use the default. Keep the environment stable during execution. Builds with
lock-free GCC-compatible integer atomics cache the first setting.

The policy applies to DX-managed user blocks, including global and local
allocations, zero-filled blocks and resizing. A rejected resize preserves
the original block. DXSetMemorySize controls the arena budget separately.
Arena reservations, unrelated system malloc calls and C++ new allocations
are outside this policy. Each DX allocator still has its own capacity limits.

Run the POSIX policy test from the source root with

    cc -pthread tests/hardening/block-policy.c -o block-policy
    DX_LOCAL_ALLOC_LIMIT=64 ./block-policy
