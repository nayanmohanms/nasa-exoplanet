# make_koi_header.py
# Clean a NASA Exoplanet Archive KOI CSV by removing preamble lines,
# promoting the first real row to header, and mapping common KOI columns
# to the model's expected feature names. Outputs koi_mapped.csv.

import pandas as pd

RAW = "koi_data.csv"
CLEAN = "koi_data_clean.csv"
MAPPED = "koi_mapped.csv"

def read_tolerant_no_header(path: str) -> pd.DataFrame:
    # Read without header, tolerant to mixed delimiters/comments
    return pd.read_csv(path, sep=None, engine="python", on_bad_lines="skip", header=None)

def drop_preamble(df: pd.DataFrame) -> pd.DataFrame:
    # Remove leading rows that start with '#' in first column
    mask = ~df[0].astype(str).str.startswith("#")
    df = df[mask].reset_index(drop=True)
    if df.empty:
        raise RuntimeError("All rows were dropped as preamble. Check the input file.")
    return df

def promote_header(df: pd.DataFrame) -> pd.DataFrame:
    header = df.iloc[0].astype(str).tolist()
    df = df.iloc[1:].reset_index(drop=True)
    df.columns = [h.strip() for h in header]
    return df

def build_renames(cols_lower: dict) -> dict:
    ren = {}

    def pick(*names):
        for n in names:
            if n in cols_lower:
                return cols_lower[n]
        return None

    def r(tgt, aliases):
        src = pick(*[a.lower() for a in aliases])
        if src:
            ren[src] = tgt

    # Planet/orbit
    r("pl_orbper", ["koi_period","period"])
    r("pl_rade", ["koi_prad","planet_radius","radius"])
    r("pl_ratror", ["koi_ror","rp_rs","radius_ratio"])
    r("pl_imppar", ["koi_impact","impact"])
    r("pl_orbeccen", ["koi_eccen","eccentricity","e"])
    r("pl_orbsmax", ["koi_sma","semi_major_axis","a","a_au"])
    r("pl_orbtper", ["koi_t0","tperi","tp"])

    # Stellar
    r("st_rad", ["koi_srad","st_rad","rstar"])
    r("st_mass", ["koi_smass","st_mass","mstar"])
    r("st_teff", ["koi_steff","st_teff","teff"])
    r("st_logg", ["koi_slogg","st_logg","logg"])
    r("st_met", ["koi_smet","st_met","feh"])
    r("st_dens", ["koi_sdens","st_dens","rho_star","rho_s"])

    # Detection flags (if present)
    r("tran_flag", ["tran_flag","is_transit","transit_flag"])
    r("rv_flag", ["rv_flag","is_rv","rv_detected"])
    r("ttv_flag", ["ttv_flag","is_ttv","ttv_detected"])

    # Discovery
    r("disc_year", ["disc_year","discovery_year","year"])
    r("disc_facility", ["disc_facility","facility","mission","survey"])
    r("discoverymethod", ["discoverymethod","disc_method","method"])

    # Multiplicity/system
    r("sy_pnum", ["sy_pnum","num_planets","koi_count"])
    r("sy_snum", ["sy_snum"])
    r("sy_mnum", ["sy_mnum"])

    # Transit/light-curve helpful fields (if present)
    r("transit_snr", ["transit_snr","snr","bls_snr"])
    r("num_transits", ["num_transits","n_transits","transit_count"])
    r("odd_even_depth_diff", ["odd_even_depth_diff","odd_even","depth_odd_even_diff"])
    r("tran_dur", ["tran_dur","transit_duration","koi_duration","toi_duration"])

    return ren

def main():
    # 1) Read raw and strip preamble, promote header
    df0 = read_tolerant_no_header(RAW)
    df1 = drop_preamble(df0)
    df2 = promote_header(df1)
    # Save a clean version with real header (optional)
    df2.to_csv(CLEAN, index=False)

    # 2) Build renames from detected columns
    cols_lower = {c.lower(): c for c in df2.columns}
    ren = build_renames(cols_lower)
    df3 = df2.rename(columns=ren)

    # 3) Write mapped CSV for the model
    df3.to_csv(MAPPED, index=False)

    # 4) Print summary
    want = ["pl_orbper","pl_rade","pl_ratror","pl_imppar","st_rad","st_mass","st_teff","disc_year","disc_facility"]
    present = [c for c in want if c in df3.columns]
    print(f"Wrote {CLEAN} and {MAPPED}")
    print("Mapped key columns present:", present)
    print("Total columns:", len(df3.columns), "| Rows:", len(df3))

if __name__ == "__main__":
    main()
