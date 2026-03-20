from __future__ import annotations

from pathlib import Path

import pandas as pd
import pyreadstat


BASE_DIR = Path(__file__).resolve().parent
PACKAGE_DIR = BASE_DIR.parent
RAW_DIR = PACKAGE_DIR / "raw_data"
RESULTS_DIR = PACKAGE_DIR / "results"

DETAIL_PATH = RAW_DIR / "local_input" / "Detailed.xlsx"
OFFICIAL_2010_2019_PATH = RAW_DIR / "onet" / "2010_to_2019_Crosswalk.csv"
OFFICIAL_2019_SOC_PATH = RAW_DIR / "onet" / "2019_to_SOC_Crosswalk.csv"
OFFICIAL_ISCO_SOC_PATH = RAW_DIR / "bls_ilo" / "ISCO_SOC_Crosswalk_from_ilo.xls"
KSCO_ISCO_PATH = RAW_DIR / "local_input" / "한국표준직업분류(KSCO 8차)-국제표준직업분류(ISCO-08) 연계표_20251103085955.xlsx"
IBS_DIR = RAW_DIR / "ibs" / "onetsoc_to_isco_cws_ibs"


def clean_str(value: object) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if text.lower() == "nan":
        return ""
    return text


def soc_from_onet(onet_code: str) -> str:
    return clean_str(onet_code).split(".")[0]


def soc_numeric_from_onet(onet_code: str) -> str:
    return soc_from_onet(onet_code).replace("-", "")


def load_onet_detail() -> pd.DataFrame:
    df = pd.read_excel(
        DETAIL_PATH,
        sheet_name="O-NET-SOC 2019 Occupation Listi",
        header=3,
        dtype=str,
        engine="openpyxl",
    )
    df = df.rename(
        columns={
            "O*NET-SOC 2019 Code": "onet_soc_2019_code",
            "O*NET-SOC 2019 Title": "onet_soc_2019_title",
            "O*NET-SOC 2019 Description": "onet_soc_2019_description",
        }
    )
    df = df[["onet_soc_2019_code", "onet_soc_2019_title", "onet_soc_2019_description"]].copy()
    for col in df.columns:
        df[col] = df[col].map(clean_str)
    df = df[df["onet_soc_2019_code"] != ""].drop_duplicates().reset_index(drop=True)
    return df


def load_onet_2010_2019_bridge() -> pd.DataFrame:
    df = pd.read_csv(OFFICIAL_2010_2019_PATH, dtype=str)
    df = df.rename(
        columns={
            "O*NET-SOC 2010 Code": "onet_soc_2010_code",
            "O*NET-SOC 2010 Title": "onet_soc_2010_title",
            "O*NET-SOC 2019 Code": "onet_soc_2019_code",
            "O*NET-SOC 2019 Title": "onet_soc_2019_title_bridge",
        }
    )
    for col in df.columns:
        df[col] = df[col].map(clean_str)
    return df[
        [
            "onet_soc_2019_code",
            "onet_soc_2019_title_bridge",
            "onet_soc_2010_code",
            "onet_soc_2010_title",
        ]
    ].drop_duplicates()


def load_onet_2019_soc() -> pd.DataFrame:
    df = pd.read_csv(OFFICIAL_2019_SOC_PATH, dtype=str)
    df = df.rename(
        columns={
            "O*NET-SOC 2019 Code": "onet_soc_2019_code",
            "O*NET-SOC 2019 Title": "onet_soc_2019_title_soc",
            "2018 SOC Code": "soc_2018_code",
            "2018 SOC Title": "soc_2018_title",
        }
    )
    for col in df.columns:
        df[col] = df[col].map(clean_str)
    return df[
        ["onet_soc_2019_code", "onet_soc_2019_title_soc", "soc_2018_code", "soc_2018_title"]
    ].drop_duplicates()


def load_official_soc_isco() -> pd.DataFrame:
    df = pd.read_excel(
        OFFICIAL_ISCO_SOC_PATH,
        sheet_name="2010 SOC to ISCO-08",
        header=6,
        dtype=str,
        engine="xlrd",
    )
    df = df.rename(
        columns={
            "2010 SOC Code": "soc_2010_code",
            "2010 SOC Title": "soc_2010_title",
            "part": "soc_to_isco_part",
            "ISCO-08 Code": "isco08_code",
            "ISCO-08 Title EN": "isco08_title",
        }
    )
    df = df[
        ["soc_2010_code", "soc_2010_title", "soc_to_isco_part", "isco08_code", "isco08_title"]
    ].copy()
    for col in df.columns:
        df[col] = df[col].map(clean_str)
    df = df[(df["soc_2010_code"] != "") & (df["isco08_code"] != "")]
    return df.drop_duplicates().reset_index(drop=True)


def load_ibs_soc_isco() -> pd.DataFrame:
    df, _ = pyreadstat.read_dta(str(IBS_DIR / "soc10_isco08.dta"))
    df = df.rename(columns={"soc10": "soc_2010_numeric", "isco08": "isco08_code"})
    df["soc_2010_numeric"] = df["soc_2010_numeric"].astype("Int64").astype(str)
    df["isco08_code"] = df["isco08_code"].astype("Int64").astype(str)
    return df.drop_duplicates().reset_index(drop=True)


def load_isco_ksco() -> pd.DataFrame:
    df = pd.read_excel(
        KSCO_ISCO_PATH,
        sheet_name="3-2. (연계표) ISCO(08)-KSCO(8차)",
        header=5,
        dtype=str,
        engine="openpyxl",
    )
    df = df.rename(
        columns={
            "세분류": "isco08_code",
            "세분류 영문명": "isco08_title_en_sheet",
            "세분류.1": "ksco_code_raw",
            "Unnamed: 4": "ksco_title_ko",
        }
    )
    df = df[["isco08_code", "isco08_title_en_sheet", "ksco_code_raw", "ksco_title_ko"]].copy()
    for col in df.columns:
        df[col] = df[col].ffill().map(clean_str)
    df = df[(df["isco08_code"] != "") & (df["ksco_code_raw"] != "")]
    df["ksco_code"] = df["ksco_code_raw"].str.replace("*", "", regex=False).str.replace("#", "", regex=False).str.strip()
    df["ksco_link_markers"] = (
        df["ksco_code_raw"]
        .apply(lambda x: "".join(ch for ch in x if ch in {"*", "#"}))
    )
    df["ksco_is_multi_link"] = df["ksco_code_raw"].str.contains(r"\*", regex=True)
    df["ksco_is_cross_major"] = df["ksco_code_raw"].str.contains(r"#", regex=True)
    return df.drop_duplicates().reset_index(drop=True)


def add_ambiguity_flags(df: pd.DataFrame, method_name: str) -> pd.DataFrame:
    counts = (
        df.groupby("onet_soc_2019_code")["isco08_code"]
        .nunique(dropna=True)
        .rename("n_isco08_matches")
        .reset_index()
    )
    df = df.merge(counts, on="onet_soc_2019_code", how="left")
    df["is_ambiguous"] = df["n_isco08_matches"].fillna(0).gt(1)
    df["mapping_method"] = method_name
    return df


def build_official_long(
    onet_detail: pd.DataFrame,
    bridge_2010_2019: pd.DataFrame,
    onet_2019_soc: pd.DataFrame,
    official_soc_isco: pd.DataFrame,
) -> pd.DataFrame:
    df = onet_detail.merge(bridge_2010_2019, on="onet_soc_2019_code", how="left")
    df = df.merge(onet_2019_soc[["onet_soc_2019_code", "soc_2018_code", "soc_2018_title"]], on="onet_soc_2019_code", how="left")
    df["soc_2010_code"] = df["onet_soc_2010_code"].map(soc_from_onet)
    df["soc_2010_numeric"] = df["onet_soc_2010_code"].map(soc_numeric_from_onet)
    df = df.merge(official_soc_isco, on="soc_2010_code", how="left")
    df["mapping_stage_path"] = "O*NET-SOC 2019 -> O*NET-SOC 2010 -> 2010 SOC -> ISCO-08"
    df["bridge_source"] = "O*NET 2010_to_2019_Crosswalk.csv reversed"
    df["isco_source"] = "BLS ISCO_SOC_Crosswalk (ILO mirror)"
    df = add_ambiguity_flags(df, "official")
    columns = [
        "onet_soc_2019_code",
        "onet_soc_2019_title",
        "onet_soc_2019_description",
        "soc_2018_code",
        "soc_2018_title",
        "onet_soc_2010_code",
        "onet_soc_2010_title",
        "soc_2010_code",
        "soc_2010_numeric",
        "soc_2010_title",
        "soc_to_isco_part",
        "isco08_code",
        "isco08_title",
        "n_isco08_matches",
        "is_ambiguous",
        "mapping_method",
        "mapping_stage_path",
        "bridge_source",
        "isco_source",
    ]
    return df[columns].drop_duplicates().sort_values(
        ["onet_soc_2019_code", "onet_soc_2010_code", "isco08_code"]
    )


def build_ibs_long(
    onet_detail: pd.DataFrame,
    bridge_2010_2019: pd.DataFrame,
    onet_2019_soc: pd.DataFrame,
    ibs_soc_isco: pd.DataFrame,
    official_soc_isco: pd.DataFrame,
) -> pd.DataFrame:
    isco_titles = (
        official_soc_isco[["isco08_code", "isco08_title"]]
        .drop_duplicates()
        .sort_values(["isco08_code", "isco08_title"])
        .drop_duplicates(subset=["isco08_code"], keep="first")
    )
    df = onet_detail.merge(bridge_2010_2019, on="onet_soc_2019_code", how="left")
    df = df.merge(onet_2019_soc[["onet_soc_2019_code", "soc_2018_code", "soc_2018_title"]], on="onet_soc_2019_code", how="left")
    df["soc_2010_code"] = df["onet_soc_2010_code"].map(soc_from_onet)
    df["soc_2010_numeric"] = df["onet_soc_2010_code"].map(soc_numeric_from_onet)
    df = df.merge(ibs_soc_isco, on="soc_2010_numeric", how="left")
    df = df.merge(isco_titles, on="isco08_code", how="left")
    df["mapping_stage_path"] = "O*NET-SOC 2019 -> O*NET-SOC 2010 -> IBS soc10_isco08.dta -> ISCO-08"
    df["bridge_source"] = "O*NET 2010_to_2019_Crosswalk.csv reversed"
    df["isco_source"] = "IBS soc10_isco08.dta"
    df = add_ambiguity_flags(df, "ibs")
    columns = [
        "onet_soc_2019_code",
        "onet_soc_2019_title",
        "onet_soc_2019_description",
        "soc_2018_code",
        "soc_2018_title",
        "onet_soc_2010_code",
        "onet_soc_2010_title",
        "soc_2010_code",
        "soc_2010_numeric",
        "isco08_code",
        "isco08_title",
        "n_isco08_matches",
        "is_ambiguous",
        "mapping_method",
        "mapping_stage_path",
        "bridge_source",
        "isco_source",
    ]
    return df[columns].drop_duplicates().sort_values(
        ["onet_soc_2019_code", "onet_soc_2010_code", "isco08_code"]
    )


def build_summary(long_df: pd.DataFrame) -> pd.DataFrame:
    summary = (
        long_df.groupby(["onet_soc_2019_code", "onet_soc_2019_title"], dropna=False)
        .agg(
            n_rows=("onet_soc_2019_code", "size"),
            n_onet2010_matches=("onet_soc_2010_code", pd.Series.nunique),
            n_soc2010_matches=("soc_2010_code", pd.Series.nunique),
            n_isco08_matches=("isco08_code", pd.Series.nunique),
            n_soc2018_matches=("soc_2018_code", pd.Series.nunique),
        )
        .reset_index()
    )
    summary["is_ambiguous"] = summary["n_isco08_matches"].gt(1)
    summary["has_unmatched_bridge"] = summary["n_onet2010_matches"].eq(0)
    summary["has_unmatched_isco"] = summary["n_isco08_matches"].eq(0)
    return summary.sort_values("onet_soc_2019_code")


def build_comparison(official_long: pd.DataFrame, ibs_long: pd.DataFrame) -> pd.DataFrame:
    official_sets = (
        official_long.groupby("onet_soc_2019_code")["isco08_code"]
        .apply(lambda s: sorted({x for x in s if clean_str(x)}))
        .rename("official_isco08_codes")
        .reset_index()
    )
    ibs_sets = (
        ibs_long.groupby("onet_soc_2019_code")["isco08_code"]
        .apply(lambda s: sorted({x for x in s if clean_str(x)}))
        .rename("ibs_isco08_codes")
        .reset_index()
    )
    comparison = official_sets.merge(ibs_sets, on="onet_soc_2019_code", how="outer")
    comparison["official_isco08_codes"] = comparison["official_isco08_codes"].apply(lambda x: x if isinstance(x, list) else [])
    comparison["ibs_isco08_codes"] = comparison["ibs_isco08_codes"].apply(lambda x: x if isinstance(x, list) else [])
    comparison["official_count"] = comparison["official_isco08_codes"].apply(len)
    comparison["ibs_count"] = comparison["ibs_isco08_codes"].apply(len)
    comparison["shared_isco08_codes"] = comparison.apply(
        lambda row: sorted(set(row["official_isco08_codes"]) & set(row["ibs_isco08_codes"])),
        axis=1,
    )
    comparison["official_only_isco08_codes"] = comparison.apply(
        lambda row: sorted(set(row["official_isco08_codes"]) - set(row["ibs_isco08_codes"])),
        axis=1,
    )
    comparison["ibs_only_isco08_codes"] = comparison.apply(
        lambda row: sorted(set(row["ibs_isco08_codes"]) - set(row["official_isco08_codes"])),
        axis=1,
    )
    comparison["same_isco08_set"] = comparison.apply(
        lambda row: set(row["official_isco08_codes"]) == set(row["ibs_isco08_codes"]),
        axis=1,
    )
    for col in [
        "official_isco08_codes",
        "ibs_isco08_codes",
        "shared_isco08_codes",
        "official_only_isco08_codes",
        "ibs_only_isco08_codes",
    ]:
        comparison[col] = comparison[col].apply(lambda values: "|".join(values))
    return comparison.sort_values("onet_soc_2019_code")


def build_isco_ksco_long(long_df: pd.DataFrame, isco_ksco: pd.DataFrame, method_name: str) -> pd.DataFrame:
    df = long_df.merge(isco_ksco, on="isco08_code", how="left")
    df["mapping_method_ksco"] = f"{method_name}_to_ksco_via_isco"
    return df.sort_values(
        ["onet_soc_2019_code", "isco08_code", "ksco_code", "ksco_code_raw"]
    )


def build_isco_ksco_summary(long_df: pd.DataFrame) -> pd.DataFrame:
    summary = (
        long_df.groupby(["onet_soc_2019_code", "onet_soc_2019_title"], dropna=False)
        .agg(
            n_isco08_matches=("isco08_code", pd.Series.nunique),
            n_ksco_matches=("ksco_code", pd.Series.nunique),
            n_rows=("onet_soc_2019_code", "size"),
        )
        .reset_index()
    )
    summary["is_isco_ambiguous"] = summary["n_isco08_matches"].gt(1)
    summary["is_ksco_ambiguous"] = summary["n_ksco_matches"].gt(1)
    summary["has_unmatched_ksco"] = summary["n_ksco_matches"].eq(0)
    return summary.sort_values("onet_soc_2019_code")


def write_outputs() -> None:
    onet_detail = load_onet_detail()
    bridge_2010_2019 = load_onet_2010_2019_bridge()
    onet_2019_soc = load_onet_2019_soc()
    official_soc_isco = load_official_soc_isco()
    ibs_soc_isco = load_ibs_soc_isco()
    isco_ksco = load_isco_ksco()

    official_long = build_official_long(
        onet_detail=onet_detail,
        bridge_2010_2019=bridge_2010_2019,
        onet_2019_soc=onet_2019_soc,
        official_soc_isco=official_soc_isco,
    )
    ibs_long = build_ibs_long(
        onet_detail=onet_detail,
        bridge_2010_2019=bridge_2010_2019,
        onet_2019_soc=onet_2019_soc,
        ibs_soc_isco=ibs_soc_isco,
        official_soc_isco=official_soc_isco,
    )

    official_summary = build_summary(official_long)
    ibs_summary = build_summary(ibs_long)
    comparison = build_comparison(official_long, ibs_long)
    official_ksco_long = build_isco_ksco_long(official_long, isco_ksco, "official")
    ibs_ksco_long = build_isco_ksco_long(ibs_long, isco_ksco, "ibs")
    official_ksco_summary = build_isco_ksco_summary(official_ksco_long)
    ibs_ksco_summary = build_isco_ksco_summary(ibs_ksco_long)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    official_long.to_csv(RESULTS_DIR / "official_onet2019_to_isco08_long.csv", index=False, encoding="utf-8-sig")
    official_summary.to_csv(RESULTS_DIR / "official_onet2019_to_isco08_summary.csv", index=False, encoding="utf-8-sig")
    ibs_long.to_csv(RESULTS_DIR / "ibs_onet2019_to_isco08_long.csv", index=False, encoding="utf-8-sig")
    ibs_summary.to_csv(RESULTS_DIR / "ibs_onet2019_to_isco08_summary.csv", index=False, encoding="utf-8-sig")
    comparison.to_csv(RESULTS_DIR / "official_vs_ibs_comparison.csv", index=False, encoding="utf-8-sig")
    official_ksco_long.to_csv(RESULTS_DIR / "official_onet2019_to_isco08_to_ksco8_long.csv", index=False, encoding="utf-8-sig")
    official_ksco_summary.to_csv(RESULTS_DIR / "official_onet2019_to_isco08_to_ksco8_summary.csv", index=False, encoding="utf-8-sig")
    ibs_ksco_long.to_csv(RESULTS_DIR / "ibs_onet2019_to_isco08_to_ksco8_long.csv", index=False, encoding="utf-8-sig")
    ibs_ksco_summary.to_csv(RESULTS_DIR / "ibs_onet2019_to_isco08_to_ksco8_summary.csv", index=False, encoding="utf-8-sig")

    print("official_long_rows", len(official_long))
    print("official_summary_rows", len(official_summary))
    print("ibs_long_rows", len(ibs_long))
    print("ibs_summary_rows", len(ibs_summary))
    print("comparison_rows", len(comparison))
    print("official_ksco_long_rows", len(official_ksco_long))
    print("official_ksco_summary_rows", len(official_ksco_summary))
    print("ibs_ksco_long_rows", len(ibs_ksco_long))
    print("ibs_ksco_summary_rows", len(ibs_ksco_summary))


if __name__ == "__main__":
    write_outputs()
