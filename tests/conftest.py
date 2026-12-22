import os

# Preserve the expert tool inventory used by the existing regression suite.
# Simple-profile registration is tested explicitly through an MCP subprocess.
os.environ.setdefault("PAD_MCP_PROFILE", "expert")
