import os
import sys

print("--- Diagnostic Check ---")

# 1. Check Current Working Directory
cwd = os.getcwd()
print(f"\n[INFO] Current Working Directory:\n{cwd}\n")

# 2. Check Python's Search Path
print("[INFO] Python's Search Path (sys.path):")
for path in sys.path:
    print(f"- {path}")

# 3. Check for essential files from the current directory
print("\n[INFO] Checking for required files and folders:")
paths_to_check = {
    "email_agent folder": "email_agent",
    "email_agent/__init__.py": os.path.join("email_agent", "__init__.py"),
    "email_agent/agent.py": os.path.join("email_agent", "agent.py"),
}
for name, path in paths_to_check.items():
    exists = "Found" if os.path.exists(path) else "MISSING"
    print(f"- {name}: {exists}")

# 4. Attempt the import
print("\n[INFO] Attempting the import 'from email_agent import root_agent'...")
try:
    from email_agent import root_agent
    print("\n[SUCCESS] The import was successful!")
    print(f"Type of root_agent: {type(root_agent)}")
except ImportError as e:
    print(f"\n[FAILURE] The import failed with the following error:\n{e}")
except Exception as e:
    print(f"\n[FAILURE] A different error occurred:\n{e}")

print("\n--- End of Diagnostic Check ---")