"""Copy shared modules directly into processor directory"""
import shutil
from pathlib import Path

shared_dir = Path("lambda/shared")
processor_dir = Path("lambda/processor")

# Copy all Python files from shared to processor
for py_file in shared_dir.glob("*.py"):
    dest = processor_dir / py_file.name
    print(f"Copying {py_file} -> {dest}")
    shutil.copy2(py_file, dest)

print("\nDone! Shared modules copied to processor directory.")
print("Now run: cd aws-infrastructure && sam build && sam deploy --no-confirm-changeset")
