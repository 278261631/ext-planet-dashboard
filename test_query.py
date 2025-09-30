"""
Simple test script for exoplanet query functionality
"""

from exoplanet_query import ExoplanetQuery

def test_basic_query():
    """Test basic query functionality"""
    print("Testing Exoplanet Query Tool")
    print("="*60)
    
    query = ExoplanetQuery()
    
    # Test 1: Query a few exoplanets
    print("\nTest 1: Querying 10 exoplanets...")
    data = query.query_all_planets(limit=10)
    if data:
        query.display_results()
        query.get_statistics()
        print("Test 1: PASSED")
    else:
        print("Test 1: FAILED")
    
    # Test 2: Search by name
    print("\n" + "="*60)
    print("\nTest 2: Searching for 'Kepler-186 f'...")
    data = query.query_by_name("Kepler-186 f")
    if data:
        query.display_results()
        print("Test 2: PASSED")
    else:
        print("Test 2: FAILED")
    
    # Test 3: Query by discovery method
    print("\n" + "="*60)
    print("\nTest 3: Querying Transit method planets...")
    data = query.query_by_discovery_method("Transit", limit=5)
    if data:
        query.display_results()
        print("Test 3: PASSED")
    else:
        print("Test 3: FAILED")
    
    # Test 4: Query habitable zone
    print("\n" + "="*60)
    print("\nTest 4: Querying potentially habitable exoplanets...")
    data = query.query_habitable_zone(temp_min=250, temp_max=320, limit=5)
    if data:
        query.display_results()
        print("Test 4: PASSED")
    else:
        print("Test 4: FAILED")
    
    print("\n" + "="*60)
    print("All tests completed!")
    print("="*60)

if __name__ == "__main__":
    try:
        test_basic_query()
    except Exception as e:
        print(f"Error during testing: {e}")
        import traceback
        traceback.print_exc()

