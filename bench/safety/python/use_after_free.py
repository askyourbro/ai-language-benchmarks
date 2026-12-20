"""DEMO: why Python cannot have a use-after-free.

`del` removes a name, not the object. The object stays alive as long as anything
still refers to it (reference counting), so the "old pointer" is always valid.
Python pays for this safety with garbage-collection/reference-counting overhead.
"""
import sys


class Session:
    def __init__(self, name, is_admin):
        self.name, self.is_admin = name, is_admin


session = Session("guest", False)
old_reference = session
print("references to the session object:", sys.getrefcount(session) - 1)

del session  # "free" it... only the name is gone
message = Session("hacker", True)  # a new allocation

print("old reference still sees:", old_reference.name, "is_admin =", old_reference.is_admin)
print("-> the object was never freed, because a reference still existed")
