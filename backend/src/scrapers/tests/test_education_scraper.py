"""
Test Education Scraper Integration
==================================

Simple test to verify education scraper functionality and integration
"""

import sys
sys.path.append('.')

from scrapers import EducationScraper
import json

def test_education_scraper():
    """Test education scraper functionality"""
    print("🎓 Testing Education Scraper")
    print("="*50)
    
    try:
        # Initialize scraper
        scraper = EducationScraper(scrape_mode="central")
        print("✅ Education scraper initialized")
        
        # Get statistics
        stats = scraper.get_statistics()
        print(f"📊 Education Scraper Statistics:")
        print(f"   Central schemes: {stats.get('central_schemes', 0)}")
        print(f"   State schemes: {stats.get('state_schemes', 0)}")
        print(f"   Total schemes: {stats.get('total_schemes', 0)}")
        
        # Cleanup
        scraper.cleanup()
        print("✅ Test completed successfully")
        
        return stats
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return None

def test_scrapers_integration():
    """Test integration with existing scrapers"""
    print("\n🔄 Testing Scrapers Integration")
    print("="*50)
    
    try:
        from scrapers import AgricultureScraper, EducationScraper
        
        print("✅ AgricultureScraper import successful")
        print("✅ EducationScraper import successful")
        
        # Quick stats from both
        ag_scraper = AgricultureScraper()
        ed_scraper = EducationScraper()
        
        ag_stats = ag_scraper.get_statistics()
        ed_stats = ed_scraper.get_statistics()
        
        print(f"\n📈 Combined Statistics:")
        print(f"   Agriculture schemes: {ag_stats.get('total_schemes', 0)}")
        print(f"   Education schemes: {ed_stats.get('total_schemes', 0)}")
        total_schemes = ag_stats.get('total_schemes', 0) + ed_stats.get('total_schemes', 0)
        print(f"   🎯 Total schemes available: {total_schemes}")
        
        ag_scraper.cleanup()
        ed_scraper.cleanup()
        
        return True
        
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Education Scraper Tests")
    print("="*60)
    
    # Test 1: Education scraper functionality
    stats = test_education_scraper()
    
    # Test 2: Integration with existing scrapers
    integration_success = test_scrapers_integration()
    
    print("\n" + "="*60)
    print("📋 TEST SUMMARY")
    print("="*60)
    
    if stats:
        print("✅ Education scraper test: PASSED")
        print(f"   Found {stats.get('total_schemes', 0)} education schemes in database")
    else:
        print("❌ Education scraper test: FAILED")
    
    if integration_success:
        print("✅ Scrapers integration test: PASSED")
    else:
        print("❌ Scrapers integration test: FAILED")
    
    print("="*60)
