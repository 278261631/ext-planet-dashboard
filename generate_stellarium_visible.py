#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Generate Stellarium Script for Visible Transit Exoplanets
Filter planets that will transit within 12 hours from specified time and location
"""

import pandas as pd
import sys
from datetime import datetime, timedelta
import numpy as np


def jd_to_datetime(jd):
    """Convert Julian Date to datetime"""
    return datetime(2000, 1, 1, 12) + timedelta(days=jd - 2451545.0)


def datetime_to_jd(dt):
    """Convert datetime to Julian Date"""
    delta = dt - datetime(2000, 1, 1, 12)
    return 2451545.0 + delta.total_seconds() / 86400.0


def calculate_next_transit(pl_tranmid, pl_orbper, target_jd):
    """
    Calculate the next transit time after target_jd
    
    Args:
        pl_tranmid: Transit mid-point time (JD)
        pl_orbper: Orbital period (days)
        target_jd: Target Julian Date
    
    Returns:
        Next transit JD
    """
    if pd.isna(pl_tranmid) or pd.isna(pl_orbper):
        return None
    
    # Calculate number of periods since reference transit
    periods_elapsed = (target_jd - pl_tranmid) / pl_orbper
    
    # Round up to get next transit
    next_period = np.ceil(periods_elapsed)
    
    # Calculate next transit time
    next_transit_jd = pl_tranmid + next_period * pl_orbper
    
    return next_transit_jd


def is_above_horizon(ra, dec, lat, lst):
    """
    Check if object is above horizon
    
    Args:
        ra: Right ascension (degrees)
        dec: Declination (degrees)
        lat: Observer latitude (degrees)
        lst: Local sidereal time (hours)
    
    Returns:
        True if above horizon
    """
    # Convert to radians
    ra_rad = np.radians(ra)
    dec_rad = np.radians(dec)
    lat_rad = np.radians(lat)
    
    # Hour angle
    ha = np.radians(lst * 15) - ra_rad
    
    # Altitude
    sin_alt = np.sin(dec_rad) * np.sin(lat_rad) + np.cos(dec_rad) * np.cos(lat_rad) * np.cos(ha)
    alt = np.arcsin(sin_alt)
    
    # Above horizon if altitude > 0
    return np.degrees(alt) > 0


def calculate_lst(lon, jd):
    """
    Calculate Local Sidereal Time
    
    Args:
        lon: Longitude (degrees, positive east)
        jd: Julian Date
    
    Returns:
        LST in hours (0-24)
    """
    # Days since J2000.0
    d = jd - 2451545.0
    
    # Greenwich Mean Sidereal Time at 0h UT
    gmst = 18.697374558 + 24.06570982441908 * d
    
    # Local Sidereal Time
    lst = gmst + lon / 15.0
    
    # Normalize to 0-24 hours
    lst = lst % 24
    
    return lst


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


def filter_visible_transits(df, obs_time, obs_lon, obs_lat, time_window_hours=12):
    """
    Filter planets that will transit within time window and are visible
    
    Args:
        df: DataFrame with planet data
        obs_time: Observation time (datetime)
        obs_lon: Observer longitude (degrees, positive east)
        obs_lat: Observer latitude (degrees)
        time_window_hours: Time window in hours
    
    Returns:
        Filtered DataFrame with next_transit_jd column
    """
    print(f"Filtering transits visible from:")
    print(f"  Location: Lon {obs_lon}°, Lat {obs_lat}°")
    print(f"  Time: {obs_time}")
    print(f"  Window: {time_window_hours} hours\n")
    
    # Convert observation time to JD
    obs_jd = datetime_to_jd(obs_time)
    end_jd = obs_jd + time_window_hours / 24.0
    
    # Filter planets with required data
    df_filtered = df[
        df['transit_depth_calculated'].notna() &
        df['pl_orbper'].notna() &
        df['pl_tranmid'].notna()
    ].copy()
    
    print(f"Planets with transit timing data: {len(df_filtered)}")
    
    # Calculate next transit for each planet
    df_filtered['next_transit_jd'] = df_filtered.apply(
        lambda row: calculate_next_transit(row['pl_tranmid'], row['pl_orbper'], obs_jd),
        axis=1
    )
    
    # Filter transits within time window
    df_filtered = df_filtered[
        (df_filtered['next_transit_jd'] >= obs_jd) &
        (df_filtered['next_transit_jd'] <= end_jd)
    ]
    
    print(f"Transits within {time_window_hours}h window: {len(df_filtered)}")
    
    # Check visibility at transit time
    visible_planets = []
    for idx, row in df_filtered.iterrows():
        transit_jd = row['next_transit_jd']
        lst = calculate_lst(obs_lon, transit_jd)
        
        if is_above_horizon(row['ra'], row['dec'], obs_lat, lst):
            visible_planets.append(idx)
    
    df_visible = df_filtered.loc[visible_planets].copy()
    
    print(f"Visible transits: {len(df_visible)}\n")
    
    return df_visible


def get_color_by_depth(depth):
    """Determine color based on transit depth value"""
    if pd.isna(depth):
        return None
    
    if 0.8 <= depth < 4.9:
        return "#FFFF00"  # Yellow
    elif 4.9 <= depth < 8.0:
        return "#FF0000"  # Red
    else:
        return None


def generate_stellarium_script(df, output_file, obs_time, obs_lon, obs_lat):
    """Generate Stellarium script file"""
    print(f"Generating Stellarium script: {output_file}")

    # Calculate timezone offset from longitude (approximate)
    # UTC+8 for longitude around 120 degrees
    tz_offset = int(round(obs_lon / 15.0))
    tz_str = f"UTC+{tz_offset}" if tz_offset >= 0 else f"UTC{tz_offset}"
    
    # Filter by depth range
    df_filtered = df[
        (df['transit_depth_calculated'] >= 0.8) &
        (df['transit_depth_calculated'] < 8.0)
    ].copy()
    
    print(f"After depth filter (0.8-8.0%): {len(df_filtered)} planets\n")
    
    if len(df_filtered) == 0:
        print("No planets found matching criteria!")
        return
    
    # Sort by transit time
    df_filtered = df_filtered.sort_values('next_transit_jd')
    
    with open(output_file, 'w', encoding='utf-8') as f:
        # Write header
        f.write("// Stellarium Script: Visible Transit Exoplanets\n")
        f.write(f"// Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} {tz_str}\n")
        f.write(f"// Observation time: {obs_time.strftime('%Y-%m-%d %H:%M:%S')} {tz_str}\n")
        f.write(f"// Location: Lon {obs_lon}, Lat {obs_lat}\n")
        f.write(f"// Total visible transits: {len(df_filtered)}\n")
        f.write("//\n")
        f.write("// Color coding:\n")
        f.write("//   Yellow: Transit depth 0.8% - 4.9%\n")
        f.write("//   Red:    Transit depth 4.9% - 8.0%\n")
        f.write("//\n\n")
        
        # Clear existing labels
        f.write("// Clear existing labels\n")
        f.write("LabelMgr.deleteAllLabels();\n\n")
        
        # Add labels
        f.write("// Add exoplanet labels (sorted by transit time)\n")
        
        for idx, row in df_filtered.iterrows():
            planet_name = row['pl_name']
            ra = row['ra']
            dec = row['dec']
            depth = row['transit_depth_calculated']
            period = row.get('pl_orbper')
            transit_jd = row['next_transit_jd']
            transit_dt = jd_to_datetime(transit_jd)
            
            color = get_color_by_depth(depth)
            if color is None:
                continue
            
            # Format label with transit time (including timezone)
            time_str = transit_dt.strftime('%m-%d %H:%M')
            time_str_with_tz = f"{time_str} {tz_str}"
            if pd.notna(period):
                label_text = f"{planet_name} ({depth:.2f}%, P={period:.2f}d, T={time_str_with_tz})"
            else:
                label_text = f"{planet_name} ({depth:.2f}%, T={time_str_with_tz})"
            
            f.write(f'LabelMgr.labelEquatorial("{label_text}", ')
            f.write(f'"{ra:.6f}", "{dec:.6f}", true, 12, "{color}");\n')
        
        f.write("\n// Script complete\n")
        f.write(f'core.debug("Loaded {len(df_filtered)} visible transit labels");\n')
    
    print(f"Successfully generated {output_file}")
    print(f"Total labels: {len(df_filtered)}\n")


def main(obs_date=None, obs_lon=120.0, obs_lat=40.0, time_window=12):
    """
    Main function

    Args:
        obs_date: Observation datetime (default: today 18:00)
        obs_lon: Observer longitude in degrees, positive east (default: 120.0)
        obs_lat: Observer latitude in degrees (default: 40.0)
        time_window: Time window in hours (default: 12)
    """
    print("\n")
    print("="*80)
    print("STELLARIUM VISIBLE TRANSIT SCRIPT GENERATOR")
    print("="*80)
    print("\n")

    # Default parameters
    if obs_date is None:
        obs_date = datetime.now().replace(hour=18, minute=0, second=0, microsecond=0)

    print(f"Settings:")
    print(f"  Observation time: {obs_date}")
    print(f"  Location: Lon {obs_lon}°E, Lat {obs_lat}°N")
    print(f"  Time window: {time_window} hours\n")
    
    # Load data
    df = load_transit_data()
    if df is None:
        return

    # Filter visible transits
    df_visible = filter_visible_transits(df, obs_date, obs_lon, obs_lat, time_window)

    if len(df_visible) == 0:
        print("No visible transits found in the specified time window.")
        print("Try increasing the time window or changing the observation time.")
        return

    # Generate script
    generate_stellarium_script(
        df_visible,
        'stellarium_visible_transits.ssc',
        obs_date,
        obs_lon,
        obs_lat
    )
    
    print("="*80)
    print("GENERATION COMPLETE!")
    print("="*80)
    print("\nFile created:")
    print("  stellarium_visible_transits.ssc - Visible transit script")
    print("\n")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description='Generate Stellarium script for visible transit exoplanets'
    )
    parser.add_argument('--lon', type=float, default=120.0,
                        help='Observer longitude (degrees, positive east, default: 120.0)')
    parser.add_argument('--lat', type=float, default=40.0,
                        help='Observer latitude (degrees, default: 40.0)')
    parser.add_argument('--hours', type=int, default=12,
                        help='Time window in hours (default: 12)')
    parser.add_argument('--date', type=str, default=None,
                        help='Observation date (YYYY-MM-DD, default: today)')
    parser.add_argument('--time', type=str, default='18:00',
                        help='Observation time (HH:MM, default: 18:00)')

    args = parser.parse_args()

    # Parse date and time
    if args.date:
        date_str = f"{args.date} {args.time}"
        obs_date = datetime.strptime(date_str, '%Y-%m-%d %H:%M')
    else:
        obs_date = datetime.now().replace(hour=int(args.time.split(':')[0]),
                                         minute=int(args.time.split(':')[1]),
                                         second=0, microsecond=0)

    try:
        main(obs_date=obs_date, obs_lon=args.lon, obs_lat=args.lat, time_window=args.hours)
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user. Exiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

