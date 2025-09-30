#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Export All Transit Exoplanets
Query and export all exoplanets discovered by Transit method with transit depth highlighted
"""

import sys
import pandas as pd
from astroquery.ipac.nexsci.nasa_exoplanet_archive import NasaExoplanetArchive
from datetime import datetime
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def query_transit_planets():
    """Query all exoplanets discovered by Transit method"""
    print("="*80)
    print("TRANSIT EXOPLANETS EXPORT TOOL")
    print("="*80)
    print("\nQuerying NASA Exoplanet Archive for Transit planets...")
    print("This may take a few minutes...\n")
    
    try:
        data = NasaExoplanetArchive.query_criteria(
            table="ps",
            select="*",
            where="discoverymethod like '%Transit%'"
        )
        
        if len(data) == 0:
            print("No transit planets found")
            return None
        
        print(f"Successfully retrieved {len(data)} transit exoplanets\n")
        return data
        
    except Exception as e:
        print(f"Error querying data: {e}")
        return None


def calculate_transit_depth(df):
    """Calculate transit depth from radius ratio if not available"""
    print("Calculating transit depths...")

    # Add calculated transit depth column
    df['transit_depth_calculated'] = pd.Series(dtype='float64')
    df['transit_depth_ppm'] = pd.Series(dtype='float64')
    df['transit_depth_source'] = pd.Series(dtype='str')

    for idx, row in df.iterrows():
        depth = None
        source = None

        # Try to get direct transit depth measurement
        if pd.notna(row.get('pl_trandep')):
            depth = float(row['pl_trandep'])
            source = 'Direct Measurement'
        # Calculate from radius ratio
        elif pd.notna(row.get('pl_ratror')):
            depth = float(row['pl_ratror'] ** 2) * 100
            source = 'Calculated from Rp/Rs'
        # Calculate from planet and stellar radii
        elif pd.notna(row.get('pl_radj')) and pd.notna(row.get('st_rad')):
            radius_ratio = float(row['pl_radj']) * 0.10045 / float(row['st_rad'])
            depth = (radius_ratio ** 2) * 100
            source = 'Calculated from Rp and Rs'

        if depth is not None:
            df.at[idx, 'transit_depth_calculated'] = depth
            df.at[idx, 'transit_depth_ppm'] = depth * 10000
            df.at[idx, 'transit_depth_source'] = source

    # Ensure numeric types
    df['transit_depth_calculated'] = pd.to_numeric(df['transit_depth_calculated'], errors='coerce')
    df['transit_depth_ppm'] = pd.to_numeric(df['transit_depth_ppm'], errors='coerce')

    valid_depths = df['transit_depth_calculated'].notna().sum()
    print(f"Transit depth available for {valid_depths} out of {len(df)} planets\n")

    return df


def export_to_csv(data, filename='transit_planets_all.csv'):
    """Export data to CSV with transit depth columns"""
    print(f"Exporting to CSV: {filename}")
    
    df = data.to_pandas()
    df = calculate_transit_depth(df)
    
    # Reorder columns to put transit depth first
    transit_cols = ['pl_name', 'hostname', 'transit_depth_calculated', 'transit_depth_ppm', 
                    'transit_depth_source', 'pl_ratror', 'pl_trandep']
    
    other_cols = [col for col in df.columns if col not in transit_cols]
    ordered_cols = transit_cols + other_cols
    
    # Only include columns that exist
    ordered_cols = [col for col in ordered_cols if col in df.columns]
    df = df[ordered_cols]
    
    # Sort by transit depth (descending)
    df = df.sort_values('transit_depth_calculated', ascending=False, na_position='last')
    
    df.to_csv(filename, index=False)
    print(f"Successfully exported {len(df)} planets to {filename}\n")
    
    return df


def export_to_excel(data, filename='transit_planets_highlighted.xlsx', max_rows=5000):
    """Export data to Excel with transit depth highlighted"""
    print(f"Exporting to Excel with highlighting: {filename}")
    print(f"Note: Excel export limited to top {max_rows} planets by transit depth")

    df = data.to_pandas()
    df = calculate_transit_depth(df)

    # Select key columns for Excel export
    key_columns = [
        'pl_name', 'hostname', 'transit_depth_calculated', 'transit_depth_ppm',
        'transit_depth_source', 'pl_ratror', 'pl_trandep', 'pl_trandur',
        'pl_tranmid', 'pl_orbper', 'pl_orbincl', 'pl_rade', 'pl_radj',
        'pl_bmasse', 'pl_bmassj', 'pl_dens', 'pl_eqt', 'st_rad', 'st_mass',
        'st_teff', 'sy_dist', 'disc_year', 'disc_facility'
    ]

    # Only include columns that exist
    available_cols = [col for col in key_columns if col in df.columns]
    df_export = df[available_cols].copy()

    # Sort by transit depth (descending)
    df_export = df_export.sort_values('transit_depth_calculated', ascending=False, na_position='last')

    # Limit rows for Excel (Excel can be slow with large datasets)
    if len(df_export) > max_rows:
        df_export = df_export.head(max_rows)
        print(f"Limiting to top {max_rows} planets for Excel export")
    
    # Create Excel file
    df_export.to_excel(filename, index=False, sheet_name='Transit Planets')
    
    # Apply formatting
    wb = openpyxl.load_workbook(filename)
    ws = wb['Transit Planets']
    
    # Define styles
    header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF', size=11)
    
    # Transit depth highlight colors
    depth_fill = PatternFill(start_color='FFD700', end_color='FFD700', fill_type='solid')
    depth_font = Font(bold=True, size=11)
    
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Format header row
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border
    
    # Find transit depth columns
    depth_cols = []
    for idx, col in enumerate(df_export.columns, 1):
        if 'transit_depth' in col.lower():
            depth_cols.append(idx)
    
    # Format data rows
    for row_idx in range(2, ws.max_row + 1):
        for col_idx in range(1, ws.max_column + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.border = border
            cell.alignment = Alignment(horizontal='left', vertical='center')
            
            # Highlight transit depth columns
            if col_idx in depth_cols:
                cell.fill = depth_fill
                cell.font = depth_font
                cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Adjust column widths
    for col_idx in range(1, ws.max_column + 1):
        col_letter = get_column_letter(col_idx)
        col_name = df_export.columns[col_idx - 1]
        
        if 'transit_depth' in col_name.lower():
            ws.column_dimensions[col_letter].width = 20
        elif col_name in ['pl_name', 'hostname', 'transit_depth_source']:
            ws.column_dimensions[col_letter].width = 25
        else:
            ws.column_dimensions[col_letter].width = 15
    
    # Freeze first row
    ws.freeze_panes = 'A2'
    
    wb.save(filename)
    print(f"Successfully exported {len(df_export)} planets to {filename}")
    print(f"Transit depth columns are highlighted in gold\n")
    
    return df_export


def print_summary_statistics(df):
    """Print summary statistics about transit planets"""
    print("="*80)
    print("TRANSIT PLANETS SUMMARY STATISTICS")
    print("="*80)
    
    print(f"\nTotal Transit Planets: {len(df)}")
    
    # Transit depth statistics
    valid_depths = df['transit_depth_calculated'].notna()
    if valid_depths.sum() > 0:
        depths = df.loc[valid_depths, 'transit_depth_calculated']
        print(f"\nTransit Depth Statistics ({valid_depths.sum()} planets):")
        print(f"  Mean:                {depths.mean():.4f} %")
        print(f"  Median:              {depths.median():.4f} %")
        print(f"  Min:                 {depths.min():.4f} %")
        print(f"  Max:                 {depths.max():.4f} %")
        print(f"  Std Dev:             {depths.std():.4f} %")
        
        # Top 10 deepest transits
        print(f"\nTop 10 Deepest Transits:")
        print("-"*80)
        top10 = df.nlargest(10, 'transit_depth_calculated')[
            ['pl_name', 'transit_depth_calculated', 'transit_depth_ppm']
        ]
        for idx, row in top10.iterrows():
            if pd.notna(row['transit_depth_calculated']):
                print(f"  {row['pl_name']:30s}  {row['transit_depth_calculated']:8.4f} %  "
                      f"({row['transit_depth_ppm']:10.2f} ppm)")
    
    # Discovery year statistics
    if 'disc_year' in df.columns:
        valid_years = df['disc_year'].notna()
        if valid_years.sum() > 0:
            print(f"\nDiscovery Year Range:")
            print(f"  First:               {int(df.loc[valid_years, 'disc_year'].min())}")
            print(f"  Latest:              {int(df.loc[valid_years, 'disc_year'].max())}")
    
    # Distance statistics
    if 'sy_dist' in df.columns:
        valid_dist = df['sy_dist'].notna()
        if valid_dist.sum() > 0:
            dists = df.loc[valid_dist, 'sy_dist']
            print(f"\nDistance Statistics (parsecs):")
            print(f"  Mean:                {dists.mean():.2f} pc")
            print(f"  Median:              {dists.median():.2f} pc")
            print(f"  Min:                 {dists.min():.2f} pc")
            print(f"  Max:                 {dists.max():.2f} pc")
    
    print("\n" + "="*80 + "\n")


def main():
    """Main function"""
    print("\n")
    
    # Query transit planets
    data = query_transit_planets()
    
    if data is None:
        print("Failed to retrieve data. Exiting...")
        return
    
    # Export to CSV
    df = export_to_csv(data)
    
    # Export to Excel with highlighting
    try:
        df_excel = export_to_excel(data)
    except Exception as e:
        print(f"Warning: Could not create Excel file: {e}")
        print("CSV file was created successfully.\n")
    
    # Print summary statistics
    print_summary_statistics(df)
    
    print("="*80)
    print("EXPORT COMPLETE!")
    print("="*80)
    print("\nFiles created:")
    print("  1. transit_planets_all.csv - Complete data with all columns")
    print("  2. transit_planets_highlighted.xlsx - Key columns with transit depth highlighted")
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

