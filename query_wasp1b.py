#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Query WASP-1 b Exoplanet
Display properties with emphasis on transit depth
"""

import sys
from astroquery.ipac.nexsci.nasa_exoplanet_archive import NasaExoplanetArchive
import pandas as pd
from tabulate import tabulate


def query_wasp1b():
    """Query WASP-1 b exoplanet data"""
    print("="*80)
    print("WASP-1 b Exoplanet Query")
    print("="*80)
    print("\nQuerying NASA Exoplanet Archive for WASP-1 b...\n")
    
    try:
        data = NasaExoplanetArchive.query_criteria(
            table="ps",
            select="*",
            where="pl_name like '%WASP-1 b%'"
        )
        
        if len(data) == 0:
            print("No data found for WASP-1 b")
            return None
        
        print(f"Successfully retrieved data for WASP-1 b\n")
        return data
        
    except Exception as e:
        print(f"Error querying data: {e}")
        return None


def display_basic_properties(data):
    """Display basic properties of WASP-1 b"""
    if data is None or len(data) == 0:
        return
    
    df = data.to_pandas()
    row = df.iloc[0]
    
    print("="*80)
    print("BASIC PROPERTIES")
    print("="*80)
    
    properties = [
        ("Planet Name", "pl_name"),
        ("Host Star", "hostname"),
        ("Discovery Method", "discoverymethod"),
        ("Discovery Year", "disc_year"),
        ("Discovery Facility", "disc_facility"),
    ]
    
    for label, col in properties:
        if col in df.columns and pd.notna(row[col]):
            print(f"{label:30s}: {row[col]}")
    
    print()


def display_orbital_properties(data):
    """Display orbital properties"""
    if data is None or len(data) == 0:
        return
    
    df = data.to_pandas()
    row = df.iloc[0]
    
    print("="*80)
    print("ORBITAL PROPERTIES")
    print("="*80)
    
    properties = [
        ("Orbital Period (days)", "pl_orbper", ""),
        ("Semi-Major Axis (AU)", "pl_orbsmax", ""),
        ("Eccentricity", "pl_orbeccen", ""),
        ("Inclination (degrees)", "pl_orbincl", ""),
        ("Periastron Time (BJD)", "pl_orbtper", ""),
    ]
    
    for label, col, unit in properties:
        if col in df.columns and pd.notna(row[col]):
            print(f"{label:30s}: {row[col]:.6f} {unit}")
    
    print()


def display_physical_properties(data):
    """Display physical properties"""
    if data is None or len(data) == 0:
        return
    
    df = data.to_pandas()
    row = df.iloc[0]
    
    print("="*80)
    print("PHYSICAL PROPERTIES")
    print("="*80)
    
    properties = [
        ("Planet Radius (Earth radii)", "pl_rade", "R_Earth"),
        ("Planet Radius (Jupiter radii)", "pl_radj", "R_Jup"),
        ("Planet Mass (Earth masses)", "pl_bmasse", "M_Earth"),
        ("Planet Mass (Jupiter masses)", "pl_bmassj", "M_Jup"),
        ("Planet Density (g/cm^3)", "pl_dens", "g/cm^3"),
        ("Equilibrium Temperature (K)", "pl_eqt", "K"),
        ("Surface Gravity (log10(cm/s^2))", "pl_g", ""),
    ]
    
    for label, col, unit in properties:
        if col in df.columns and pd.notna(row[col]):
            if unit:
                print(f"{label:40s}: {row[col]:.4f} {unit}")
            else:
                print(f"{label:40s}: {row[col]:.4f}")
    
    print()


def display_transit_properties(data):
    """Display transit properties with emphasis on transit depth"""
    if data is None or len(data) == 0:
        return

    df = data.to_pandas()
    row = df.iloc[0]

    print("="*80)
    print("*** TRANSIT PROPERTIES (TRANSIT DEPTH HIGHLIGHTED) ***")
    print("="*80)

    # Check for transit depth
    transit_depth_col = None
    transit_depth_value = None

    # Common transit depth column names
    possible_cols = ['pl_trandep', 'tran_depth', 'pl_transdep']
    for col in possible_cols:
        if col in df.columns and pd.notna(row[col]):
            transit_depth_col = col
            transit_depth_value = row[col]
            break

    # Calculate transit depth from radius ratio if not directly available
    calculated_depth = None
    if transit_depth_value is None and pd.notna(row.get('pl_ratror')):
        # pl_ratror is the ratio of planet radius to stellar radius
        radius_ratio = row['pl_ratror']
        calculated_depth = (radius_ratio ** 2) * 100  # Convert to percentage
        transit_depth_value = calculated_depth

    # Display transit depth prominently
    if transit_depth_value is not None:
        print("\n")
        print("╔" + "═"*78 + "╗")
        print("║" + " "*78 + "║")
        if calculated_depth is not None:
            title = "TRANSIT DEPTH (CALCULATED)"
        else:
            title = "TRANSIT DEPTH"
        print("║" + title.center(78) + "║")
        print("║" + " "*78 + "║")
        depth_str = f"{transit_depth_value:.6f} %"
        print("║" + depth_str.center(78) + "║")
        print("║" + " "*78 + "║")

        # Calculate additional information
        depth_ppm = transit_depth_value * 10000  # Convert % to ppm
        depth_fraction = transit_depth_value / 100

        ppm_str = f"{depth_ppm:.2f} ppm"
        print("║" + ppm_str.center(78) + "║")
        print("║" + " "*78 + "║")
        print("╚" + "═"*78 + "╝")
        print()

        print("Transit Depth Details:")
        print("-"*80)
        print(f"  Percentage:                              {transit_depth_value:.6f} %")
        print(f"  Parts per million (ppm):                 {depth_ppm:.2f} ppm")
        print(f"  Fraction:                                {depth_fraction:.8f}")

        # Visual representation
        print(f"\nVisual Representation (relative to stellar disk):")
        print("-"*80)
        bar_length = 50
        filled = int(bar_length * depth_fraction)
        bar = "█" * filled + "░" * (bar_length - filled)
        print(f"  [{bar}] {transit_depth_value:.4f}%")

        # Show radius ratio information
        if pd.notna(row.get('pl_ratror')):
            radius_ratio = row['pl_ratror']
            print(f"\nRadius Ratio Information:")
            print("-"*80)
            print(f"  Planet/Star Radius Ratio (Rp/Rs):        {radius_ratio:.6f}")
            print(f"  (Rp/Rs)^2 = Transit Depth:               {radius_ratio**2:.8f}")

        # Additional calculation using Jupiter and Solar radii if available
        if pd.notna(row.get('pl_radj')) and pd.notna(row.get('st_rad')):
            radius_ratio_alt = row['pl_radj'] * 0.10045 / row['st_rad']  # Convert Rjup to Rsun
            expected_depth_alt = (radius_ratio_alt ** 2) * 100
            print(f"\nAlternative Calculation (from absolute radii):")
            print("-"*80)
            print(f"  Planet Radius:                           {row['pl_radj']:.4f} R_Jup")
            print(f"  Stellar Radius:                          {row['st_rad']:.4f} R_Sun")
            print(f"  Radius Ratio:                            {radius_ratio_alt:.6f}")
            print(f"  Transit Depth:                           {expected_depth_alt:.6f} %")

        print()
    else:
        print("\n*** Transit depth data not available and cannot be calculated ***\n")
    
    # Display other transit properties
    properties = [
        ("Transit Duration (hours)", "pl_trandur", "hours"),
        ("Transit Mid-Time (BJD)", "pl_tranmid", ""),
        ("Impact Parameter", "pl_imppar", ""),
        ("Ratio of Semi-Major Axis to Stellar Radius", "pl_ratdor", ""),
        ("Ratio of Planet to Stellar Radius", "pl_ratror", ""),
    ]
    
    print("Other Transit Properties:")
    print("-"*80)
    for label, col, unit in properties:
        if col in df.columns and pd.notna(row[col]):
            if unit:
                print(f"{label:50s}: {row[col]:.6f} {unit}")
            else:
                print(f"{label:50s}: {row[col]:.6f}")
    
    print()


def display_stellar_properties(data):
    """Display host star properties"""
    if data is None or len(data) == 0:
        return
    
    df = data.to_pandas()
    row = df.iloc[0]
    
    print("="*80)
    print("HOST STAR PROPERTIES")
    print("="*80)
    
    properties = [
        ("Stellar Radius (Solar radii)", "st_rad", "R_Sun"),
        ("Stellar Mass (Solar masses)", "st_mass", "M_Sun"),
        ("Stellar Effective Temperature (K)", "st_teff", "K"),
        ("Stellar Metallicity [Fe/H]", "st_met", "dex"),
        ("Stellar Surface Gravity (log10(cm/s^2))", "st_logg", ""),
        ("Stellar Age (Gyr)", "st_age", "Gyr"),
        ("Distance (parsecs)", "sy_dist", "pc"),
    ]
    
    for label, col, unit in properties:
        if col in df.columns and pd.notna(row[col]):
            if unit:
                print(f"{label:45s}: {row[col]:.4f} {unit}")
            else:
                print(f"{label:45s}: {row[col]:.4f}")
    
    print()


def save_full_data(data, filename='wasp1b_full_data.csv'):
    """Save all available data to CSV"""
    if data is None or len(data) == 0:
        return
    
    try:
        df = data.to_pandas()
        df.to_csv(filename, index=False)
        print("="*80)
        print(f"Full data saved to: {filename}")
        print(f"Total columns: {len(df.columns)}")
        print("="*80)
    except Exception as e:
        print(f"Error saving data: {e}")


def main():
    """Main function"""
    print("\n")
    
    # Query WASP-1 b
    data = query_wasp1b()
    
    if data is None:
        print("Failed to retrieve data. Exiting...")
        return
    
    # Display all properties
    display_basic_properties(data)
    display_orbital_properties(data)
    display_physical_properties(data)
    display_transit_properties(data)  # Transit depth highlighted here
    display_stellar_properties(data)
    
    # Save full data
    save_full_data(data)
    
    print("\n" + "="*80)
    print("Query Complete!")
    print("="*80 + "\n")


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

