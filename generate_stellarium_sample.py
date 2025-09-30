#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Generate Sample Stellarium Script for Transit Exoplanets
Create a smaller sample script for testing (top 100 planets by transit depth)
"""

import pandas as pd
import sys
from datetime import datetime


def load_transit_data():
    """Load transit planets data from CSV"""
    print("Loading transit planets data...")
    
    try:
        df = pd.read_csv('transit_planets_all.csv')
        print(f"Loaded {len(df)} transit planets from CSV\n")
        
        # Filter out planets without coordinates
        df = df.dropna(subset=['ra', 'dec'])
        print(f"Found {len(df)} planets with valid coordinates\n")
        
        return df
        
    except FileNotFoundError:
        print("Error: transit_planets_all.csv not found.")
        print("Please run export_transit_planets.py first.")
        return None
    except Exception as e:
        print(f"Error loading data: {e}")
        return None


def get_color_by_depth(depth):
    """
    Determine color based on transit depth value

    Categories:
    - 0.8% <= depth < 4.9%: Yellow (medium transit)
    - 4.9% <= depth < 8.0%: Red (deep transit)
    - Others: Not included
    """
    if pd.isna(depth):
        return None  # Not included

    if 0.8 <= depth < 4.9:
        return "#FFFF00"  # Yellow - medium transit
    elif 4.9 <= depth < 8.0:
        return "#FF0000"  # Red - deep transit
    else:
        return None  # Not included


def get_category_name(depth):
    """Get category name for transit depth"""
    if pd.isna(depth):
        return "No Data"
    elif 0.8 <= depth < 4.9:
        return "Medium (0.8-4.9%)"
    elif 4.9 <= depth < 8.0:
        return "Deep (4.9-8.0%)"
    else:
        return "Out of Range"


def generate_sample_script(df, output_file='stellarium_exoplanets_sample.ssc', num_planets=100):
    """
    Generate a sample Stellarium script with top N planets by transit depth in range 0.8-8.0%

    Args:
        df: DataFrame with transit planet data
        output_file: Output script filename
        num_planets: Number of planets to include
    """
    print(f"Generating sample Stellarium script: {output_file}")
    print(f"Including top {num_planets} planets by transit depth (0.8-8.0%)\n")

    # Filter to range 0.8-8.0%
    df_filtered = df[df['transit_depth_calculated'].notna()].copy()
    df_filtered = df_filtered[
        (df_filtered['transit_depth_calculated'] >= 0.8) &
        (df_filtered['transit_depth_calculated'] < 8.0)
    ]

    print(f"Filtered to {len(df_filtered)} planets in range 0.8-8.0%")

    # Sort by transit depth and take top N
    df_sorted = df_filtered.sort_values('transit_depth_calculated', ascending=False, na_position='last')
    df_sample = df_sorted.head(num_planets)

    # Remove duplicates by planet name (keep first occurrence)
    df_sample = df_sample.drop_duplicates(subset=['pl_name'], keep='first')

    print(f"After removing duplicates: {len(df_sample)} unique planets\n")

    # Count planets by category
    categories = df_sample['transit_depth_calculated'].apply(get_category_name)
    category_counts = categories.value_counts()

    print("Planets by transit depth category:")
    for cat, count in category_counts.items():
        print(f"  {cat}: {count}")
    print()

    # Generate script
    with open(output_file, 'w', encoding='utf-8') as f:
        # Write header
        f.write("// Stellarium Script: Transit Exoplanets Sample (Top by Depth)\n")
        f.write(f"// Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"// Total planets: {len(df_sample)}\n")
        f.write(f"// Filtered range: 0.8% - 8.0% transit depth\n")
        f.write("//\n")
        f.write("// Color coding:\n")
        f.write("//   Yellow: Transit depth 0.8% - 4.9%\n")
        f.write("//   Red:    Transit depth 4.9% - 8.0%\n")
        f.write("//\n\n")

        # Clear existing labels
        f.write("// Clear existing labels\n")
        f.write("LabelMgr.deleteAllLabels();\n\n")

        # Add labels for each planet
        f.write("// Add exoplanet labels (sorted by transit depth)\n")

        for idx, row in df_sample.iterrows():
            planet_name = row['pl_name']
            ra = row['ra']
            dec = row['dec']
            depth = row['transit_depth_calculated']
            period = row.get('pl_orbper')

            # Get color based on transit depth
            color = get_color_by_depth(depth)

            # Skip if color is None (out of range)
            if color is None:
                continue

            # Format label text with depth and period
            if pd.notna(period):
                label_text = f"{planet_name} ({depth:.2f}%, P={period:.2f}d)"
            else:
                label_text = f"{planet_name} ({depth:.2f}%)"

            # Write label command
            f.write(f'LabelMgr.labelEquatorial("{label_text}", ')
            f.write(f'"{ra:.6f}", "{dec:.6f}", true, 12, "{color}");\n')

        f.write("\n// Script complete\n")
        f.write(f'core.debug("Loaded {len(df_sample)} exoplanet labels");\n')
    
    print(f"Successfully generated {output_file}")
    print(f"Total labels: {len(df_sample)}\n")
    
    return df_sample


def main():
    """Main function"""
    print("\n")
    print("="*80)
    print("STELLARIUM EXOPLANET SAMPLE SCRIPT GENERATOR")
    print("="*80)
    print("\n")
    
    # Load data
    df = load_transit_data()
    
    if df is None:
        print("Failed to load data. Exiting...")
        return
    
    # Generate sample script with top 100 planets
    df_sample = generate_sample_script(df, 
                                       output_file='stellarium_exoplanets_sample.ssc',
                                       num_planets=100)
    
    print("="*80)
    print("GENERATION COMPLETE!")
    print("="*80)
    print("\nFile created:")
    print("  stellarium_exoplanets_sample.ssc - Sample script with top 100 planets")
    print("\nTo use in Stellarium:")
    print("  1. Copy stellarium_exoplanets_sample.ssc to Stellarium scripts folder")
    print("  2. In Stellarium, press F12 to open Script Console")
    print("  3. Run the script to display exoplanet labels")
    print("\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user. Exiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

