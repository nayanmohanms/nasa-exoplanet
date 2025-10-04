
# remap_koi.py
# Read koi_mapped.csv (cleaned header) and rename columns to the model's expected names.
# Writes koi_ready.csv. Safe if some columns are missing.

import pandas as pd

INP = "koi_mapped.csv"
OUT = "koi_ready.csv"

# Edit RHS values if your file uses different names. Left-hand keys are the model's expected fields.
# This list includes common KOI export headers; missing ones are skipped.
CANDIDATE_ALIASES = {
    "pl_orbper": [
        "koi_period", "Period", "orbital_period", "pl_period"
    ],
    "pl_rade": [
        "koi_prad", "Planet Radius", "radius", "Rp", "Rp_Rearth"
    ],
    "pl_ratror": [
        "koi_ror", "rp_rs", "Radius Ratio", "depth_rprs"
    ],
    "pl_imppar": [
        "koi_impact", "impact", "Impact Parameter", "b"
    ],
    "pl_orbeccen": [
        "koi_eccen", "eccentricity", "Eccentricity", "e"
    ],
    "pl_orbsmax": [
        "koi_sma", "semi_major_axis", "Semi-major Axis", "a", "a_au"
    ],
    "pl_orbtper": [
        "koi_t0", "tperi", "tp"
    ],
    "st_rad": [
        "koi_srad", "st_rad", "Stellar Radius", "Rstar"
    ],
    "st_mass": [
        "koi_smass", "st_mass", "Stellar Mass", "Mstar"
    ],
    "st_teff": [
        "koi_steff", "st_teff", "Teff", "Tstar"
    ],
    "st_logg": [
        "koi_slogg", "st_logg", "logg"
    ],
    "st_met": [
        "koi_smet", "st_met", "Fe/H", "metallicity"
    ],
    "st_dens": [
        "koi_sdens", "st_dens", "rho_star", "rho_s", "Stellar Density"
    ],
    "disc_year": [
        "disc_year", "Discovery Year", "year"
    ],
    "disc_facility": [
        "disc_facility", "Facility", "mission", "survey"
    ],
    # Transit/light-curve helpful fields if present
    "transit_snr": [
        "transit_snr", "SNR", "bls_snr"
    ],
    "num_transits": [
        "num_transits", "N_transits", "transit_count"
    ],
    "odd_even_depth_diff": [
        "odd_even_depth_diff", "odd_even", "depth_odd_even_diff"
    ],
    "tran_dur": [
        "tran_dur", "Transit Duration", "transit_duration", "koi_duration"
    ],
}

def find_source(colmap_lower, aliases):
    for a in aliases:
        a_low = a.lower()
        if a_low in colmap_lower:
            return colmap_lower[a_low]
    return None

def main():
    df = pd.read_csv(INP)
    print("Detected columns:", list(df.columns))

    # Build rename mapping by matching aliases against existing columns (case-insensitive)
    lower = {c.lower(): c for c in df.columns}
    rename_inverse = {}
    for target, aliases in CANDIDATE_ALIASES.items():
        src = find_source(lower, aliases)
        if src is not None:
            rename_inverse[src] = target

    if not rename_inverse:
        print("No aliases matched—koi_mapped.csv may be a minimal export without expected KOI fields.")
    else:
        print("Applying renames for:", rename_inverse)

    df_out = df.rename(columns=rename_inverse)

    df_out.to_csv(OUT, index=False)

    present = [c for c in [
        "pl_orbper","pl_rade","pl_ratror","pl_imppar",
        "st_rad","st_mass","st_teff","disc_year","disc_facility"
    ] if c in df_out.columns]
    print(f"Wrote {OUT}. Mapped key columns present: {present}. Rows: {len(df_out)} | Cols: {len(df_out.columns)}")

if __name__ == "__main__":
    main()
