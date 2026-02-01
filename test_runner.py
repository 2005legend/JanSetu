#!/usr/bin/env python3
"""
JanSetu Test Runner
Runs all property-based tests and integration tests
"""

import subprocess
import sys
import os
from loguru import logger

def run_tests():
    """Run all JanSetu tests"""
    logger.info("🧪 Starting JanSetu test suite...")
    
    # Test categories
    test_files = [
        "tests/test_telegram_bot.py",
        "tests/test_gemini_service.py", 
        "tests/test_rpa_service.py",
        "tests/test_integration.py"
    ]
    
    total_passed = 0
    total_failed = 0
    
    for test_file in test_files:
        if not os.path.exists(test_file):
            logger.warning(f"⚠️ Test file not found: {test_file}")
            continue
            
        logger.info(f"🔍 Running tests in {test_file}...")
        
        try:
            # Run pytest for each file
            result = subprocess.run([
                sys.executable, "-m", "pytest", 
                test_file, "-v", "--tb=short"
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"✅ {test_file} - All tests passed")
                total_passed += 1
            else:
                logger.error(f"❌ {test_file} - Some tests failed")
                logger.error(f"Error output: {result.stderr}")
                total_failed += 1
                
        except Exception as e:
            logger.error(f"❌ Error running {test_file}: {str(e)}")
            total_failed += 1
    
    # Summary
    logger.info(f"\n📊 Test Summary:")
    logger.info(f"✅ Passed: {total_passed}")
    logger.info(f"❌ Failed: {total_failed}")
    
    if total_failed == 0:
        logger.info("🎉 All tests passed!")
        return True
    else:
        logger.error("💥 Some tests failed!")
        return False

def run_property_tests():
    """Run property-based tests specifically"""
    logger.info("🎯 Running property-based tests...")
    
    try:
        # Run with hypothesis
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "tests/", "-v", "--hypothesis-show-statistics"
        ], capture_output=True, text=True)
        
        logger.info("Property test output:")
        logger.info(result.stdout)
        
        if result.stderr:
            logger.warning("Property test warnings:")
            logger.warning(result.stderr)
        
        return result.returncode == 0
        
    except Exception as e:
        logger.error(f"❌ Error running property tests: {str(e)}")
        return False

def main():
    """Main test runner"""
    if len(sys.argv) > 1 and sys.argv[1] == "property":
        success = run_property_tests()
    else:
        success = run_tests()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()