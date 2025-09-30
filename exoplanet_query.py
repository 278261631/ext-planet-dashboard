#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Exoplanet Query Tool
Query exoplanet parameters from NASA Exoplanet Archive
"""

import sys
from astroquery.ipac.nexsci.nasa_exoplanet_archive import NasaExoplanetArchive
import pandas as pd
from tabulate import tabulate


class ExoplanetQuery:
    """Query exoplanet data from NASA Exoplanet Archive"""
    
    def __init__(self):
        self.data = None
        
    def query_all_planets(self, limit=None):
        """
        Query all confirmed exoplanets
        
        Args:
            limit: Maximum number of results to return (None for all)
        """
        print("Querying NASA Exoplanet Archive...")
        try:
            # Query the Planetary Systems table
            self.data = NasaExoplanetArchive.query_criteria(
                table="ps",
                select="pl_name,hostname,sy_dist,pl_orbper,pl_rade,pl_bmasse,pl_eqt,discoverymethod,disc_year",
                order="pl_name"
            )
            
            if limit:
                self.data = self.data[:limit]
                
            print(f"Successfully retrieved {len(self.data)} exoplanets")
            return self.data
            
        except Exception as e:
            print(f"Error querying data: {e}")
            return None
    
    def query_by_name(self, planet_name):
        """
        Query specific exoplanet by name
        
        Args:
            planet_name: Name of the exoplanet
        """
        print(f"Searching for exoplanet: {planet_name}")
        try:
            self.data = NasaExoplanetArchive.query_criteria(
                table="ps",
                select="*",
                where=f"pl_name like '%{planet_name}%'"
            )
            
            if len(self.data) == 0:
                print(f"No exoplanet found with name: {planet_name}")
                return None
                
            print(f"Found {len(self.data)} matching exoplanet(s)")
            return self.data
            
        except Exception as e:
            print(f"Error querying data: {e}")
            return None
    
    def query_by_discovery_method(self, method, limit=20):
        """
        Query exoplanets by discovery method
        
        Args:
            method: Discovery method (e.g., 'Transit', 'Radial Velocity')
            limit: Maximum number of results
        """
        print(f"Searching for exoplanets discovered by: {method}")
        try:
            self.data = NasaExoplanetArchive.query_criteria(
                table="ps",
                select="pl_name,hostname,sy_dist,pl_orbper,pl_rade,pl_bmasse,discoverymethod,disc_year",
                where=f"discoverymethod like '%{method}%'",
                order="disc_year desc"
            )
            
            if limit:
                self.data = self.data[:limit]
                
            print(f"Found {len(self.data)} exoplanet(s)")
            return self.data
            
        except Exception as e:
            print(f"Error querying data: {e}")
            return None
    
    def query_habitable_zone(self, temp_min=200, temp_max=350, limit=20):
        """
        Query potentially habitable exoplanets based on equilibrium temperature
        
        Args:
            temp_min: Minimum equilibrium temperature (K)
            temp_max: Maximum equilibrium temperature (K)
            limit: Maximum number of results
        """
        print(f"Searching for potentially habitable exoplanets (Temp: {temp_min}-{temp_max}K)...")
        try:
            self.data = NasaExoplanetArchive.query_criteria(
                table="ps",
                select="pl_name,hostname,sy_dist,pl_orbper,pl_rade,pl_bmasse,pl_eqt,discoverymethod",
                where=f"pl_eqt > {temp_min} and pl_eqt < {temp_max}",
                order="pl_eqt"
            )
            
            if limit:
                self.data = self.data[:limit]
                
            print(f"Found {len(self.data)} potentially habitable exoplanet(s)")
            return self.data
            
        except Exception as e:
            print(f"Error querying data: {e}")
            return None
    
    def display_results(self, max_rows=50):
        """Display query results in a formatted table"""
        if self.data is None or len(self.data) == 0:
            print("No data to display")
            return
        
        # Convert to pandas DataFrame for better display
        df = self.data.to_pandas()
        
        # Rename columns for better readability
        column_names = {
            'pl_name': 'Planet Name',
            'hostname': 'Host Star',
            'sy_dist': 'Distance (pc)',
            'pl_orbper': 'Orbital Period (days)',
            'pl_rade': 'Radius (Earth)',
            'pl_bmasse': 'Mass (Earth)',
            'pl_eqt': 'Eq. Temp (K)',
            'discoverymethod': 'Discovery Method',
            'disc_year': 'Discovery Year'
        }
        
        # Select and rename available columns
        available_cols = [col for col in column_names.keys() if col in df.columns]
        df_display = df[available_cols].copy()
        df_display.columns = [column_names[col] for col in available_cols]
        
        # Limit rows
        if len(df_display) > max_rows:
            print(f"\nShowing first {max_rows} of {len(df_display)} results:\n")
            df_display = df_display.head(max_rows)
        else:
            print(f"\nShowing all {len(df_display)} results:\n")
        
        # Display as formatted table
        print(tabulate(df_display, headers='keys', tablefmt='grid', showindex=False, floatfmt='.2f'))
    
    def save_to_csv(self, filename='exoplanets.csv'):
        """Save query results to CSV file"""
        if self.data is None or len(self.data) == 0:
            print("No data to save")
            return
        
        try:
            df = self.data.to_pandas()
            df.to_csv(filename, index=False)
            print(f"\nData saved to: {filename}")
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def get_statistics(self):
        """Display statistics about the queried data"""
        if self.data is None or len(self.data) == 0:
            print("No data available")
            return
        
        df = self.data.to_pandas()
        
        print("\n" + "="*60)
        print("EXOPLANET STATISTICS")
        print("="*60)
        print(f"Total number of exoplanets: {len(df)}")
        
        if 'pl_rade' in df.columns:
            valid_radius = df['pl_rade'].dropna()
            if len(valid_radius) > 0:
                print(f"\nRadius (Earth radii):")
                print(f"  Mean: {valid_radius.mean():.2f}")
                print(f"  Median: {valid_radius.median():.2f}")
                print(f"  Min: {valid_radius.min():.2f}")
                print(f"  Max: {valid_radius.max():.2f}")
        
        if 'pl_bmasse' in df.columns:
            valid_mass = df['pl_bmasse'].dropna()
            if len(valid_mass) > 0:
                print(f"\nMass (Earth masses):")
                print(f"  Mean: {valid_mass.mean():.2f}")
                print(f"  Median: {valid_mass.median():.2f}")
                print(f"  Min: {valid_mass.min():.2f}")
                print(f"  Max: {valid_mass.max():.2f}")
        
        if 'sy_dist' in df.columns:
            valid_dist = df['sy_dist'].dropna()
            if len(valid_dist) > 0:
                print(f"\nDistance (parsecs):")
                print(f"  Mean: {valid_dist.mean():.2f}")
                print(f"  Median: {valid_dist.median():.2f}")
                print(f"  Min: {valid_dist.min():.2f}")
                print(f"  Max: {valid_dist.max():.2f}")
        
        if 'discoverymethod' in df.columns:
            print(f"\nDiscovery Methods:")
            method_counts = df['discoverymethod'].value_counts()
            for method, count in method_counts.items():
                print(f"  {method}: {count}")
        
        print("="*60 + "\n")


def print_menu():
    """Print interactive menu"""
    print("\n" + "="*60)
    print("EXOPLANET QUERY TOOL")
    print("="*60)
    print("1. Query all exoplanets (limited to 50)")
    print("2. Search exoplanet by name")
    print("3. Query by discovery method")
    print("4. Query potentially habitable exoplanets")
    print("5. Display statistics")
    print("6. Save results to CSV")
    print("0. Exit")
    print("="*60)


def main():
    """Main interactive program"""
    query = ExoplanetQuery()
    
    while True:
        print_menu()
        choice = input("\nEnter your choice (0-6): ").strip()
        
        if choice == '0':
            print("Exiting program. Goodbye!")
            break
            
        elif choice == '1':
            query.query_all_planets(limit=50)
            query.display_results()
            
        elif choice == '2':
            name = input("Enter exoplanet name (partial match supported): ").strip()
            if name:
                query.query_by_name(name)
                query.display_results()
            else:
                print("Invalid name")
                
        elif choice == '3':
            print("\nCommon discovery methods:")
            print("  - Transit")
            print("  - Radial Velocity")
            print("  - Imaging")
            print("  - Microlensing")
            method = input("Enter discovery method: ").strip()
            if method:
                query.query_by_discovery_method(method, limit=30)
                query.display_results()
            else:
                print("Invalid method")
                
        elif choice == '4':
            query.query_habitable_zone(temp_min=200, temp_max=350, limit=30)
            query.display_results()
            
        elif choice == '5':
            query.get_statistics()
            
        elif choice == '6':
            filename = input("Enter filename (default: exoplanets.csv): ").strip()
            if not filename:
                filename = 'exoplanets.csv'
            query.save_to_csv(filename)
            
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user. Exiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)

