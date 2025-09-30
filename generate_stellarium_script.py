#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Generate Stellarium Script for Transit Exoplanets
Read transit_planets_highlighted.xlsx and generate Stellarium script
to display exoplanet names with transit depth color coding
"""

import pandas as pd
import sys
from datetime import datetime


def load_transit_data():
    """Load transit planets data from CSV (which has coordinates)"""
    print("Loading transit planets data...")
    
    try:
        # Use CSV file because it has coordinate information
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

    Returns RGB color string for Stellarium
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


def generate_stellarium_script(df, output_file='stellarium_exoplanets.ssc', max_planets=None):
    """
    Generate Stellarium script file

    Args:
        df: DataFrame with transit planet data
        output_file: Output script filename
        max_planets: Maximum number of planets to include (None for all)
    """
    print(f"Generating Stellarium script: {output_file}")

    # Filter planets by transit depth range (0.8-8.0%)
    df_filtered = df[df['transit_depth_calculated'].notna()].copy()
    df_filtered = df_filtered[
        (df_filtered['transit_depth_calculated'] >= 0.8) &
        (df_filtered['transit_depth_calculated'] < 8.0)
    ]

    print(f"Filtered to {len(df_filtered)} planets with transit depth 0.8-8.0%")

    if max_planets:
        df_filtered = df_filtered.head(max_planets)
        print(f"Limiting to {max_planets} planets")

    # Count planets by category
    categories = df_filtered['transit_depth_calculated'].apply(get_category_name)
    category_counts = categories.value_counts()

    print("\nPlanets by transit depth category:")
    for cat, count in category_counts.items():
        print(f"  {cat}: {count}")
    print()
    
    # Generate script
    with open(output_file, 'w', encoding='utf-8') as f:
        # Write header
        f.write("// Stellarium Script: Transit Exoplanets with Depth Color Coding\n")
        f.write(f"// Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"// Total planets: {len(df_filtered)}\n")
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
        f.write("// Add exoplanet labels\n")

        for idx, row in df_filtered.iterrows():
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
            # LabelMgr.labelEquatorial(text, ra, dec, visible, fontSize, color)
            f.write(f'LabelMgr.labelEquatorial("{label_text}", ')
            f.write(f'"{ra:.6f}", "{dec:.6f}", true, 12, "{color}");\n')

        f.write("\n// Script complete\n")
        f.write(f'core.debug("Loaded {len(df_filtered)} exoplanet labels");\n')

    print(f"Successfully generated {output_file}")
    print(f"Total labels: {len(df_filtered)}\n")


def generate_summary_report(df, output_file='stellarium_script_summary.txt'):
    """Generate a summary report of the script"""
    print(f"Generating summary report: {output_file}")

    # Filter to range 0.8-8.0%
    df_filtered = df[df['transit_depth_calculated'].notna()].copy()
    df_filtered = df_filtered[
        (df_filtered['transit_depth_calculated'] >= 0.8) &
        (df_filtered['transit_depth_calculated'] < 8.0)
    ]

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*80 + "\n")
        f.write("STELLARIUM EXOPLANET SCRIPT SUMMARY\n")
        f.write("="*80 + "\n\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total planets (filtered 0.8-8.0%): {len(df_filtered)}\n\n")

        # Statistics by category
        f.write("TRANSIT DEPTH CATEGORIES\n")
        f.write("-"*80 + "\n")
        categories = df_filtered['transit_depth_calculated'].apply(get_category_name)
        category_counts = categories.value_counts()

        for cat in ["Deep (4.9-8.0%)", "Medium (0.8-4.9%)"]:
            if cat in category_counts:
                count = category_counts[cat]
                pct = count / len(df_filtered) * 100
                f.write(f"{cat:20s}: {count:6d} ({pct:5.1f}%)\n")

        f.write("\n")

        # Top 10 in range
        f.write("TOP 10 IN RANGE (0.8-8.0%)\n")
        f.write("-"*80 + "\n")
        top_10 = df_filtered.nlargest(10, 'transit_depth_calculated')
        for idx, row in top_10.iterrows():
            name = row['pl_name']
            depth = row['transit_depth_calculated']
            host = row['hostname']
            f.write(f"{name:20s} {depth:8.2f}%  (Host: {host})\n")

        f.write("\n")

        # Color coding reference
        f.write("COLOR CODING REFERENCE\n")
        f.write("-"*80 + "\n")
        f.write("Yellow (#FFFF00): Transit depth 0.8% - 4.9%\n")
        f.write("Red (#FF0000):    Transit depth 4.9% - 8.0%\n")
        f.write("\n")

        f.write("="*80 + "\n")

    print(f"Summary report saved to {output_file}\n")


def main():
    """Main function"""
    print("\n")
    print("="*80)
    print("STELLARIUM EXOPLANET SCRIPT GENERATOR")
    print("="*80)
    print("\n")
    
    # Load data
    df = load_transit_data()
    
    if df is None:
        print("Failed to load data. Exiting...")
        return
    
    # Generate Stellarium script
    # You can limit the number of planets if needed (e.g., max_planets=1000)
    generate_stellarium_script(df, output_file='stellarium_exoplanets.ssc')
    
    # Generate summary report
    generate_summary_report(df)
    
    print("="*80)
    print("GENERATION COMPLETE!")
    print("="*80)
    print("\nFiles created:")
    print("  1. stellarium_exoplanets.ssc - Stellarium script file")
    print("  2. stellarium_script_summary.txt - Summary report")
    print("\nTo use in Stellarium:")
    print("  1. Copy stellarium_exoplanets.ssc to Stellarium scripts folder")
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

