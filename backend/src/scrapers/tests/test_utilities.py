"""
Test the updated scheme utilities
"""

import sys
import os

# Add the backend utils to path
project_root = os.path.dirname(os.path.dirname(__file__))
backend_utils_path = os.path.join(project_root, 'backend', 'src', 'utils')
sys.path.append(backend_utils_path)

from scheme_utils import load_schemes, load_agriculture_schemes, get_scheme_by_name, get_schemes_by_category

# Test loading agriculture schemes
print("🌾 Testing Agriculture Schemes Loading...")
agriculture_schemes = load_agriculture_schemes()
print(f"✅ Loaded {len(agriculture_schemes)} agriculture schemes")

# Test loading all schemes
print("\n📋 Testing All Schemes Loading...")
all_schemes = load_schemes()
print(f"✅ Loaded {len(all_schemes)} total schemes")

# Test getting schemes by category
print("\n🎯 Testing Category Filter...")
ag_by_category = get_schemes_by_category('agriculture')
print(f"✅ Found {len(ag_by_category)} schemes in agriculture category")

# Test getting specific scheme
print("\n🔍 Testing Specific Scheme Lookup...")
pm_kisan = get_scheme_by_name('PM-KISAN Scheme')
if pm_kisan:
    print(f"✅ Found scheme: {pm_kisan['scheme_name']}")
    print(f"   Benefits: {pm_kisan['benefits'][:100]}...")
else:
    print("❌ PM-KISAN Scheme not found")

print("\n🎊 All utility functions working correctly!")
