export interface ExoplanetData {
  // Critical features (top importance)
  pl_ratror?: number;
  feat_tran_and_rv?: number;
  pl_orbsmax?: number;
  st_teff?: number;
  pl_rade?: number;
  
  // Additional features (optional)
  sy_snum?: number;
  sy_pnum?: number;
  sy_mnum?: number;
  rv_flag?: number;
  tran_flag?: number;
  cb_flag?: number;
  pl_orbper?: number;
  pl_masse?: number;
  pl_eqt?: number;
  pl_insol?: number;
  pl_dens?: number;
  st_rad?: number;
  st_mass?: number;
  st_met?: number;
  st_logg?: number;
  st_age?: number;
  st_dens?: number;
  feat_has_mass_and_radius?: number;
}

export type PredictionStatus = 'CANDIDATE' | 'CONFIRMED' | 'FALSE POSITIVE' | 'REFUTED';

export interface PredictionResult {
  id: string;
  status: PredictionStatus;
  confidence: number;
  confidenceScores: {
    candidate: number;
    confirmed: number;
    falsePositive: number;
    refuted: number;
  };
  explanation: string;
  keyFeatures: Array<{
    name: string;
    value: number;
    importance: number;
  }>;
  timestamp: Date;
  inputData: ExoplanetData;
}

// Critical features for manual entry
export const CRITICAL_FIELDS: Array<keyof ExoplanetData> = [
  'pl_ratror',
  'feat_tran_and_rv',
  'pl_orbsmax',
  'st_teff',
  'pl_rade',
];

export const FIELD_DESCRIPTIONS: Record<keyof ExoplanetData, string> = {
  pl_ratror: "Ratio of planet radius to stellar radius - a key indicator of exoplanet characteristics",
  feat_tran_and_rv: "Whether the planet was detected using both transit and radial velocity methods",
  pl_orbsmax: "Average distance from the planet to its star (in Astronomical Units)",
  st_teff: "Temperature of the host star's surface (in Kelvin)",
  pl_rade: "Size of the planet compared to Earth (Earth radius = 1)",
  
  sy_snum: "Number of stars in the system",
  sy_pnum: "Number of planets in the system",
  sy_mnum: "Number of moons in the system",
  rv_flag: "Radial Velocity detection flag (0 or 1)",
  tran_flag: "Transit detection flag (0 or 1)",
  cb_flag: "Circumbinary flag (0 or 1)",
  pl_orbper: "Orbital period (days)",
  pl_masse: "Planet mass (Earth masses)",
  pl_eqt: "Equilibrium temperature (K)",
  pl_insol: "Insolation flux (Earth flux)",
  pl_dens: "Planet density (g/cm³)",
  st_rad: "Stellar radius (Solar radii)",
  st_mass: "Stellar mass (Solar masses)",
  st_met: "Stellar metallicity [Fe/H]",
  st_logg: "Stellar surface gravity (log10(cm/s²))",
  st_age: "Stellar age (Gyr)",
  st_dens: "Stellar density (g/cm³)",
  feat_has_mass_and_radius: "Has both mass and radius measurements (0 or 1)",
};
