"""
Clean up old price collector versions.
Keep only the enhanced version as price_collector.py
"""

import os
from pathlib import Path

scraper_dir = Path("Scraper")

# Files to delete
old_files = [
    "price_collector_backup.py",
    "price_collector_old.py", 
    "price_collector_enhanced.py"  # This is now the main price_collector.py
]

print("Cleaning up old price collector versions...")
print("=" * 60)

for file in old_files:
    file_path = scraper_dir / file
    if file_path.exists():
        file_path.unlink()
        print(f"✓ Deleted: {file}")
    else:
        print(f"  (not found: {file})")

print("=" * 60)
print("\n✅ Cleanup complete!")
print("Now using: price_collector.py (enhanced with 429 error handling)")

# Verify
final_files = list(scraper_dir.glob("price_collector*.py"))
print(f"\nPrice collector files remaining: {[f.name for f in final_files]}")
