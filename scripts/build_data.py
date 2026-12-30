"""Turn the raw DataCo CSV into a small, PII-free star schema (Parquet).

Requires pandas and pyarrow.
Usage:  python scripts/build_data.py path/to/DataCoSupplyChainDataset.csv
Only an allow-list of columns is read, so names, e-mails, passwords and street
addresses never reach the repository. Order ids are replaced by surrogate keys; line ids are dropped.
"""
import sys
from pathlib import Path
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data"
COLS = {
    "Order Id": "order_id", "Order Item Id": "line_id", "order date (DateOrders)": "order_ts",
    "Shipping Mode": "shipping_mode", "Days for shipping (real)": "actual_days",
    "Days for shipment (scheduled)": "promised_days", "Delivery Status": "delivery_status",
    "Late_delivery_risk": "late_flag", "Market": "market", "Order Region": "region",
    "Customer Segment": "segment", "Category Name": "category", "Department Name": "department",
    "Product Name": "product", "Sales": "gross_sales", "Order Item Discount": "discount",
    "Order Item Discount Rate": "discount_rate", "Order Item Total": "net_sales",
    "Order Profit Per Order": "profit", "Order Item Quantity": "quantity",
}


def main(src: str) -> None:
    d = pd.read_csv(src, encoding="latin-1", usecols=list(COLS)).rename(columns=COLS)
    for c in ("shipping_mode", "delivery_status", "market", "region", "segment", "category", "department", "product"):
        d[c] = d[c].str.split().str.join(" ")          # trims and collapses double spaces
    d["order_date"] = pd.to_datetime(d["order_ts"], format="%m/%d/%Y %H:%M").dt.normalize()
    d["order_key"] = d["order_id"].rank(method="dense").astype("int32")

    # --- data contract: fail loudly instead of publishing wrong numbers -------------
    order_attrs = ["order_date", "shipping_mode", "actual_days", "promised_days", "delivery_status", "late_flag", "region", "segment"]
    assert (d.groupby("order_id")[order_attrs].nunique() == 1).all().all(), "order attributes vary within an order"
    assert d["line_id"].is_unique
    shipped = d["delivery_status"] != "Shipping canceled"
    assert ((d["actual_days"] > d["promised_days"]) == (d["late_flag"] == 1))[shipped].all(), "late flag != actual > promised"
    assert (d.groupby("shipping_mode")["promised_days"].nunique() == 1).all(), "promise varies within a mode"
    assert ((d["gross_sales"] - d["discount"] - d["net_sales"]).abs() < 0.02).all(), "gross - discount != net"

    # --- dimensions --------------------------------------------------------------------
    mode = d.groupby("shipping_mode", as_index=False)["promised_days"].first().sort_values("promised_days").reset_index(drop=True)
    mode.insert(0, "mode_key", (mode.index + 1).astype("int32"))
    geo = d[["market", "region"]].drop_duplicates().sort_values(["market", "region"]).reset_index(drop=True)
    assert geo["region"].is_unique
    geo.insert(0, "geo_key", (geo.index + 1).astype("int32"))
    seg = d[["segment"]].drop_duplicates().sort_values("segment").reset_index(drop=True)
    seg.insert(0, "segment_key", (seg.index + 1).astype("int32"))
    prod = d[["product", "category", "department"]].drop_duplicates().sort_values(["department", "category", "product"]).reset_index(drop=True)
    prod.insert(0, "product_key", (prod.index + 1).astype("int32"))

    k = (d.merge(mode[["mode_key", "shipping_mode"]], on="shipping_mode").merge(geo[["geo_key", "region"]], on="region")
          .merge(seg, on="segment").merge(prod, on=["product", "category", "department"]))
    assert len(k) == len(d)

    # --- facts ---------------------------------------------------------------------------
    keys = ["order_key", "order_date", "mode_key", "geo_key", "segment_key"]
    orders = k.groupby(keys + ["actual_days", "delivery_status"], as_index=False).agg(
        net_sales=("net_sales", "sum"), profit=("profit", "sum"), line_count=("line_id", "size"))
    orders["is_shipped"] = (orders["delivery_status"] != "Shipping canceled").astype("int32")
    assert orders["order_key"].is_unique
    orders["days_over_promise"] = orders["actual_days"] - orders["mode_key"].map(mode.set_index("mode_key")["promised_days"])
    lines = k[keys + ["product_key", "quantity", "discount_rate", "gross_sales", "discount", "net_sales", "profit"]].sort_values(["order_key", "product_key"])

    margin = lines["profit"] / lines["net_sales"]
    lines["margin_band_order"] = pd.cut(margin, [-float("inf"), -1, -0.5, -0.2, 0, float("inf")], labels=[1, 2, 3, 4, 5], right=False).astype("int32")
    lines["margin_band"] = lines["margin_band_order"].map({1: "Loses over 100%", 2: "Loses 50-100%", 3: "Loses 20-50%", 4: "Loses under 20%", 5: "Break-even or profit"})
    lines["discount_band"] = pd.cut(lines["discount_rate"], [-1, 0.0001, 0.0501, 0.1001, 0.1501, 1], labels=["0%", "01-05%", "06-10%", "11-15%", "16-25%"]).astype("str")

    for f in (orders, lines):
        for c in ("gross_sales", "discount", "net_sales", "profit"):
            if c in f: f[c] = f[c].round(2)
        f["order_date"] = f["order_date"].dt.date

    OUT.mkdir(exist_ok=True)
    for name, t in dict(dim_shipping_mode=mode, dim_geography=geo, dim_segment=seg, dim_product=prod,
                        fact_orders=orders, fact_order_lines=lines).items():
        t.to_parquet(OUT / f"{name}.parquet", index=False, compression="snappy")
        print(f"{name:20} {len(t):>8,} rows  {(OUT / f'{name}.parquet').stat().st_size/1e6:6.2f} MB")


if __name__ == "__main__":
    main(sys.argv[1])
