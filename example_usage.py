"""
Example usage of the Exoplanet Query Tool
Demonstrates various query methods and data analysis
"""

from exoplanet_query import ExoplanetQuery

def example_1_basic_query():
    """Example 1: Basic query of exoplanets"""
    print("\n" + "="*60)
    print("Example 1: Query first 20 exoplanets")
    print("="*60)
    
    query = ExoplanetQuery()
    query.query_all_planets(limit=20)
    query.display_results()
    query.get_statistics()


def example_2_search_by_name():
    """Example 2: Search for specific exoplanets"""
    print("\n" + "="*60)
    print("Example 2: Search for Kepler planets")
    print("="*60)
    
    query = ExoplanetQuery()
    query.query_by_name("Kepler-22")
    query.display_results()


def example_3_discovery_methods():
    """Example 3: Compare different discovery methods"""
    print("\n" + "="*60)
    print("Example 3: Compare discovery methods")
    print("="*60)
    
    methods = ["Transit", "Radial Velocity", "Imaging"]
    
    for method in methods:
        print(f"\n--- {method} Method ---")
        query = ExoplanetQuery()
        query.query_by_discovery_method(method, limit=5)
        query.display_results(max_rows=5)


def example_4_habitable_zone():
    """Example 4: Find potentially habitable exoplanets"""
    print("\n" + "="*60)
    print("Example 4: Potentially habitable exoplanets")
    print("="*60)
    
    query = ExoplanetQuery()
    query.query_habitable_zone(temp_min=250, temp_max=320, limit=10)
    query.display_results()
    query.get_statistics()


def example_5_save_data():
    """Example 5: Query and save data to CSV"""
    print("\n" + "="*60)
    print("Example 5: Save query results to CSV")
    print("="*60)
    
    query = ExoplanetQuery()
    query.query_by_discovery_method("Transit", limit=100)
    query.display_results(max_rows=10)
    query.save_to_csv("transit_exoplanets.csv")
    print("\nData saved successfully!")


def main():
    """Run all examples"""
    print("="*60)
    print("EXOPLANET QUERY TOOL - USAGE EXAMPLES")
    print("="*60)
    
    try:
        # Run examples
        example_1_basic_query()
        example_2_search_by_name()
        example_3_discovery_methods()
        example_4_habitable_zone()
        example_5_save_data()
        
        print("\n" + "="*60)
        print("All examples completed successfully!")
        print("="*60)
        
    except Exception as e:
        print(f"\nError running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

