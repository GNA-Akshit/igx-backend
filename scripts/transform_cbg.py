import pandas as pd
import numpy as np
import re
from datetime import date

in_path = "./scripts/cbgdata_aug_2025.csv.csv"
df = pd.read_csv(in_path)

# Normalize agency column names: rename "GAIL#" to "GAIL"
df = df.rename(columns={"GAIL#": "GAIL"})

# Melt to long format: one row per agency
agency_cols = ["IOCL", "BPCL", "HPCL", "GAIL", "IGL",]
long_df = df.melt(
    id_vars=["Particulars", "Units", "file_date"],
    value_vars=agency_cols,
    var_name="agency",
    value_name="value"
)


# Clean value: turn '-' to NaN and coerce numerics where possible
long_df["value"] = long_df["value"].replace({"-": np.nan, "–": np.nan})
long_df["value"] = pd.to_numeric(long_df["value"], errors="coerce")


long_df.to_csv("./scripts/cbgdata_aug_2025_transformed.csv", index=False)