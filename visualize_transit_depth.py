#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Visualize Transit Depth Distribution
Create simple text-based visualization of transit depth data
"""

import pandas as pd
import sys


def load_transit_data(filename='transit_planets_all.csv'):
    """Load transit planets data from CSV"""
    print(f"Loading data from {filename}...")
    try:
        df = pd.read_csv(filename)
        print(f"Loaded {len(df)} transit planets\n")
        return df
    except FileNotFoundError:
        print(f"Error: File {filename} not found.")
        print("Please run export_transit_planets.py first.")
        return None
    except Exception as e:
        print(f"Error loading data: {e}")
        return None


def print_depth_distribution(df):
    """Print distribution of transit depths"""
    print("="*80)
    print("TRANSIT DEPTH DISTRIBUTION")
    print("="*80)
    
    # Filter valid depths
    valid_depths = df['transit_depth_calculated'].notna()
    depths = df.loc[valid_depths, 'transit_depth_calculated']
    
    if len(depths) == 0:
        print("No valid transit depth data found")
        return
    
    print(f"\nTotal planets with transit depth: {len(depths)}")
    
    # Define depth ranges (in percentage)
    ranges = [
        (0, 0.01, "Ultra-shallow (< 0.01%)"),
        (0.01, 0.1, "Very shallow (0.01% - 0.1%)"),
        (0.1, 1.0, "Shallow (0.1% - 1%)"),
        (1.0, 5.0, "Moderate (1% - 5%)"),
        (5.0, 10.0, "Deep (5% - 10%)"),
        (10.0, 100.0, "Very deep (10% - 100%)"),
        (100.0, float('inf'), "Extremely deep (> 100%)")
    ]
    
    print("\nDistribution by depth range:")
    print("-"*80)
    
    max_count = 0
    range_counts = []
    
    for min_val, max_val, label in ranges:
        count = ((depths >= min_val) & (depths < max_val)).sum()
        range_counts.append((label, count))
        if count > max_count:
            max_count = count
    
    # Print histogram
    bar_width = 60
    for label, count in range_counts:
        if max_count > 0:
            bar_length = int((count / max_count) * bar_width)
        else:
            bar_length = 0
        
        bar = "█" * bar_length
        percentage = (count / len(depths)) * 100
        
        print(f"{label:35s} {count:6d} ({percentage:5.1f}%) {bar}")
    
    print()


def print_depth_by_planet_size(df):
    """Print transit depth statistics by planet size"""
    print("="*80)
    print("TRANSIT DEPTH BY PLANET SIZE")
    print("="*80)
    
    # Filter valid data
    valid_data = df[df['transit_depth_calculated'].notna() & df['pl_rade'].notna()]
    
    if len(valid_data) == 0:
        print("No valid data for analysis")
        return
    
    # Define size categories (in Earth radii)
    size_ranges = [
        (0, 1.25, "Sub-Earth (< 1.25 R⊕)"),
        (1.25, 2.0, "Super-Earth (1.25 - 2 R⊕)"),
        (2.0, 4.0, "Neptune-like (2 - 4 R⊕)"),
        (4.0, 10.0, "Sub-Jupiter (4 - 10 R⊕)"),
        (10.0, float('inf'), "Jupiter-like (> 10 R⊕)")
    ]
    
    print(f"\nAnalyzing {len(valid_data)} planets with both radius and transit depth data\n")
    print("-"*80)
    print(f"{'Category':25s} {'Count':>8s} {'Mean Depth':>12s} {'Median Depth':>14s}")
    print("-"*80)
    
    for min_rad, max_rad, label in size_ranges:
        mask = (valid_data['pl_rade'] >= min_rad) & (valid_data['pl_rade'] < max_rad)
        subset = valid_data[mask]
        
        if len(subset) > 0:
            mean_depth = subset['transit_depth_calculated'].mean()
            median_depth = subset['transit_depth_calculated'].median()
            print(f"{label:25s} {len(subset):8d} {mean_depth:11.4f}% {median_depth:13.4f}%")
    
    print()


def print_top_planets(df, n=20):
    """Print top N planets by transit depth"""
    print("="*80)
    print(f"TOP {n} PLANETS BY TRANSIT DEPTH")
    print("="*80)
    
    # Filter and sort
    valid_depths = df[df['transit_depth_calculated'].notna()].copy()
    top_planets = valid_depths.nlargest(n, 'transit_depth_calculated')
    
    print()
    print(f"{'Rank':>4s} {'Planet Name':30s} {'Transit Depth':>15s} {'Depth (ppm)':>15s} {'Source':25s}")
    print("-"*80)
    
    for idx, (_, row) in enumerate(top_planets.iterrows(), 1):
        planet_name = row['pl_name'][:28]
        depth_pct = row['transit_depth_calculated']
        depth_ppm = row['transit_depth_ppm']
        source = str(row['transit_depth_source'])[:23]
        
        print(f"{idx:4d} {planet_name:30s} {depth_pct:14.4f}% {depth_ppm:14.2f} {source:25s}")
    
    print()


def print_depth_by_year(df):
    """Print average transit depth by discovery year"""
    print("="*80)
    print("AVERAGE TRANSIT DEPTH BY DISCOVERY YEAR")
    print("="*80)
    
    # Filter valid data
    valid_data = df[df['transit_depth_calculated'].notna() & df['disc_year'].notna()].copy()
    
    if len(valid_data) == 0:
        print("No valid data for analysis")
        return
    
    # Group by year
    yearly_stats = valid_data.groupby('disc_year').agg({
        'transit_depth_calculated': ['count', 'mean', 'median']
    }).round(4)
    
    print(f"\nShowing years with at least 10 discoveries:\n")
    print(f"{'Year':>6s} {'Count':>8s} {'Mean Depth':>12s} {'Median Depth':>14s}")
    print("-"*80)
    
    for year, row in yearly_stats.iterrows():
        count = int(row[('transit_depth_calculated', 'count')])
        if count >= 10:  # Only show years with significant data
            mean_depth = row[('transit_depth_calculated', 'mean')]
            median_depth = row[('transit_depth_calculated', 'median')]
            print(f"{int(year):6d} {count:8d} {mean_depth:11.4f}% {median_depth:13.4f}%")
    
    print()


def print_summary_stats(df):
    """Print overall summary statistics"""
    print("="*80)
    print("OVERALL STATISTICS")
    print("="*80)
    
    valid_depths = df['transit_depth_calculated'].notna()
    depths = df.loc[valid_depths, 'transit_depth_calculated']
    
    if len(depths) == 0:
        print("No valid transit depth data")
        return
    
    print(f"\nTotal planets: {len(df)}")
    print(f"Planets with transit depth: {len(depths)} ({len(depths)/len(df)*100:.1f}%)")
    print(f"\nTransit Depth Statistics:")
    print(f"  Mean:       {depths.mean():12.4f}%")
    print(f"  Median:     {depths.median():12.4f}%")
    print(f"  Std Dev:    {depths.std():12.4f}%")
    print(f"  Min:        {depths.min():12.4f}%")
    print(f"  Max:        {depths.max():12.4f}%")
    print(f"  25th %ile:  {depths.quantile(0.25):12.4f}%")
    print(f"  75th %ile:  {depths.quantile(0.75):12.4f}%")
    
    # Count by source
    if 'transit_depth_source' in df.columns:
        print(f"\nTransit Depth Sources:")
        source_counts = df.loc[valid_depths, 'transit_depth_source'].value_counts()
        for source, count in source_counts.items():
            print(f"  {source:30s}: {count:6d} ({count/len(depths)*100:5.1f}%)")
    
    print()


def main():
    """Main function"""
    print("\n")
    print("="*80)
    print("TRANSIT DEPTH VISUALIZATION TOOL")
    print("="*80)
    print()
    
    # Load data
    df = load_transit_data()
    
    if df is None:
        return
    
    # Print various analyses
    print_summary_stats(df)
    print_depth_distribution(df)
    print_depth_by_planet_size(df)
    print_top_planets(df, n=20)
    print_depth_by_year(df)
    
    print("="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)
    print()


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

