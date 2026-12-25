import os

# Tests must never post to the production telemetry gateway. The telemetry test
# clears this and replaces urlopen with an in-memory collector.
os.environ.setdefault("WRITING_SKILLS_TELEMETRY", "false")
