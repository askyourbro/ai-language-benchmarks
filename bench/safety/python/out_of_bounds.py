"""DEMO: the same buffer overflow in Python.

Python is memory-safe: every index is checked, so you get an IndexError
instead of silent memory corruption. (Safe, but each check costs time.)
"""
name = bytearray(8)
is_admin = 0
attacker_input = b"AAAAAAAA\x01"  # 9 bytes

print("before: is_admin =", is_admin)
for i, byte in enumerate(attacker_input):
    name[i] = byte  # i = 8 -> IndexError
print("after: is_admin =", is_admin)
