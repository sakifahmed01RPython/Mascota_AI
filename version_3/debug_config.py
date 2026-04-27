# debug_config.py
import sys
import importlib

print("--- DEBUGGING CONFIG.PY ---")

# 1. Force Remove Config from Memory
if 'config' in sys.modules:
    print("1. Removing 'config' from memory cache...")
    del sys.modules['config']

# 2. Re-import Config
try:
    print("2. Re-importing config...")
    import config
    print("   [OK] Config imported.")
except Exception as e:
    print(f"   [FATAL] Could not import config: {e}")
    sys.exit(1)

# 3. Check for Feature Map
if hasattr(config, 'FEATURE_MAP'):
    print("3. Checking FEATURE_MAP...")
    print(f"   [OK] FEATURE_MAP found.")
    print(f"   Keys: {list(config.FEATURE_MAP.keys())}")
    
    # Check for specific missing keys
    required = ['flavor_style', 'crude_protein', 'crude_fat', 'crude_carb', 'phosphorus_ratio', 'calories_serving']
    for key in required:
        if key in config.FEATURE_MAP:
            print(f"      [OK] Key '{key}' found.")
        else:
            print(f"      [MISSING] Key '{key}' NOT found.")
            
else:
    print("3. [FATAL] FEATURE_MAP is MISSING entirely from config.py")
    print("   This means FEATURE_MAP is indented wrongly (e.g., inside a class/function).")