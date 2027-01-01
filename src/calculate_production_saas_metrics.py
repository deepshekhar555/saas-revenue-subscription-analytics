from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
PROCESSED = ROOT / "data" / "processed"

REQUIRED = {
    "customers.csv": {
        "customer_id",
        "acquisition_channel",
        "country",
        "currency",
        "gross_margin_pct",
        "customer_status",
        "first_paid_date",
    },
    "subscriptions.csv": {
        "subscription_id",
        "customer_id",
        "plan",
        "billing_interval",
        "currency",
        "recurring_price",
        "discount_pct",
        "tax_amount",
        "refund_amount",
        "status",
        "start_date",
        "end_date",
        "fx_to_usd",
    },
    "subscription_events.csv": {
        "event_id",
        "subscription_id",
        "customer_id",
        "event_type",
        "event_date",
        "old_monthly_value",
        "new_monthly_value",
        "currency",
        "fx_to_usd",
        "cancellation_reason",
    },
    "marketing_spend.csv": {
        "month",
        "acquisition_channel",
        "currency",
        "marketing_spend",
        "fx_to_usd",
    },
}


def fail_if_invalid_sources():
    INTERIM.mkdir(parents=True, exist_ok=True)
    validation = []
    for name, columns in REQUIRED.items():
        path = RAW / name
        if not path.exists():
            validation.append({
                "file": name,
                "status": "missing",
                "missing_columns": "|".join(sorted(columns)),
                "row_count": 0,
            })
            continue
        frame = pd.read_csv(path)
        missing = sorted(set(columns).difference(frame.columns))
        validation.append({
            "file": name,
            "status": "invalid" if missing else "valid",
            "missing_columns": "|".join(missing),
            "row_count": len(frame),
        })

    validation_frame = pd.DataFrame(validation)
    validation_frame.to_csv(INTERIM / "production_source_validation.csv", index=False)
    print(validation_frame.to_string(index=False))

    missing_files = validation_frame.loc[validation_frame.status.eq("missing"), "file"].tolist()
    if missing_files:
        raise SystemExit(
            "Production source files are missing. Real production metrics were not calculated."
        )

    invalid_files = validation_frame.loc[validation_frame.status.eq("invalid"), "file"].tolist()
    if invalid_files:
        raise SystemExit(
            "Production source files are missing required columns: "
            f"{', '.join(invalid_files)}. Real production metrics were not calculated."
        )


def require_unique(frame, column, label):
    if frame[column].isna().any() or frame[column].duplicated().any():
        raise SystemExit(f"{label}.{column} must be present and unique.")


def require_known_ids(values, known_values, label):
    unknown = sorted(set(values.dropna()).difference(set(known_values.dropna())))
    if unknown:
        raise SystemExit(f"{label} contains unknown IDs: {unknown[:10]}")


def require_finite(frame, columns, label):
    for column in columns:
        if not np.isfinite(frame[column]).all():
            raise SystemExit(f"{label}.{column} must contain finite numeric values.")


def main():
    fail_if_invalid_sources()
    PROCESSED.mkdir(parents=True, exist_ok=True)

    customers = pd.read_csv(RAW / "customers.csv", parse_dates=["first_paid_date"])
    subscriptions = pd.read_csv(
        RAW / "subscriptions.csv", parse_dates=["start_date", "end_date"]
    )
    events = pd.read_csv(RAW / "subscription_events.csv", parse_dates=["event_date"])
    marketing = pd.read_csv(RAW / "marketing_spend.csv", parse_dates=["month"])

    for frame, column in [
        (customers, "first_paid_date"),
        (subscriptions, "start_date"),
        (subscriptions, "end_date"),
        (events, "event_date"),
        (marketing, "month"),
    ]:
        frame[column] = pd.to_datetime(frame[column], errors="coerce")

    require_unique(customers, "customer_id", "customers")
    require_unique(subscriptions, "subscription_id", "subscriptions")
    require_unique(events, "event_id", "subscription_events")
    require_known_ids(subscriptions.customer_id, customers.customer_id, "subscriptions")
    require_known_ids(events.customer_id, customers.customer_id, "subscription_events")
    require_known_ids(events.subscription_id, subscriptions.subscription_id, "subscription_events")

    subscriptions["status"] = subscriptions.status.str.lower().str.strip()
    subscriptions["billing_interval"] = subscriptions.billing_interval.str.lower().str.strip()
    events["event_type"] = events.event_type.str.lower().str.strip()

    if not subscriptions.billing_interval.isin(["monthly", "annual"]).all():
        raise SystemExit("billing_interval must be 'monthly' or 'annual'.")
    if not subscriptions.status.isin(
        ["active", "canceled", "cancelled", "ended", "expired"]
    ).all():
        raise SystemExit("Unsupported subscription status in production source.")
    if not events.event_type.isin(["new", "upgrade", "downgrade", "cancellation"]).all():
        raise SystemExit("Unsupported event_type in production source.")

    numeric_fields = {
        "subscriptions": (
            subscriptions,
            ["recurring_price", "discount_pct", "tax_amount", "refund_amount", "fx_to_usd"],
        ),
        "subscription_events": (events, ["fx_to_usd"]),
        "marketing_spend": (marketing, ["marketing_spend", "fx_to_usd"]),
    }
    for label, (frame, columns) in numeric_fields.items():
        for column in columns:
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
            if frame[column].isna().any():
                raise SystemExit(f"{label}.{column} must contain numeric values.")
        require_finite(frame, columns, label)

    for column in ["old_monthly_value", "new_monthly_value"]:
        raw_values = events[column]
        events[column] = pd.to_numeric(raw_values, errors="coerce")
        if (events[column].isna() & raw_values.notna()).any():
            raise SystemExit(f"subscription_events.{column} contains non-numeric values.")
    for column in ["old_monthly_value", "new_monthly_value"]:
        if not np.isfinite(events[column].dropna()).all():
            raise SystemExit(f"subscription_events.{column} must contain finite numeric values.")
    event_amounts_required = {
        "new": ["new_monthly_value"],
        "upgrade": ["old_monthly_value", "new_monthly_value"],
        "downgrade": ["old_monthly_value", "new_monthly_value"],
        "cancellation": ["old_monthly_value"],
    }
    for event_type, columns in event_amounts_required.items():
        if events.loc[events.event_type.eq(event_type), columns].isna().any().any():
            raise SystemExit(f"{event_type} events require monthly source values.")

    if (subscriptions.recurring_price <= 0).any():
        raise SystemExit("Production subscriptions contain non-positive recurring prices.")
    if not subscriptions.discount_pct.between(0, 1).all():
        raise SystemExit("discount_pct must be between 0 and 1.")
    if not customers.gross_margin_pct.dropna().between(0, 1).all():
        raise SystemExit("gross_margin_pct must be between 0 and 1.")
    for label, (frame, _) in numeric_fields.items():
        if (frame.fx_to_usd <= 0).any():
            raise SystemExit(f"{label}.fx_to_usd must be greater than zero.")
    if (marketing.marketing_spend < 0).any():
        raise SystemExit("marketing_spend cannot be negative.")
    if (events[["old_monthly_value", "new_monthly_value"]] < 0).any().any():
        raise SystemExit("Subscription event monthly values cannot be negative.")
    if (
        events.loc[events.event_type.eq("upgrade"), "new_monthly_value"]
        <= events.loc[events.event_type.eq("upgrade"), "old_monthly_value"]
    ).any():
        raise SystemExit("Upgrade events must increase monthly recurring value.")
    if (
        events.loc[events.event_type.eq("downgrade"), "new_monthly_value"]
        >= events.loc[events.event_type.eq("downgrade"), "old_monthly_value"]
    ).any():
        raise SystemExit("Downgrade events must decrease monthly recurring value.")
    if (
        events.loc[events.event_type.eq("cancellation"), "new_monthly_value"]
        .fillna(0)
        .ne(0)
    ).any():
        raise SystemExit("Cancellation events must have a blank or zero new monthly value.")

    if subscriptions[
        ["subscription_id", "customer_id", "status", "start_date"]
    ].isna().any().any():
        raise SystemExit("Production subscriptions contain missing required core fields.")
    if customers[["customer_id", "acquisition_channel", "first_paid_date"]].isna().any().any():
        raise SystemExit("Production customers contain missing acquisition fields.")
    if events[["event_id", "subscription_id", "customer_id", "event_type", "event_date"]].isna().any().any():
        raise SystemExit("Production events contain missing required fields.")
    if events.duplicated(["subscription_id", "event_date"]).any():
        raise SystemExit(
            "Multiple events for one subscription share an event_date; provide precise "
            "event timestamps so event order can be validated."
        )
    if marketing[["month", "acquisition_channel"]].isna().any().any():
        raise SystemExit("Marketing spend contains missing month or acquisition channel.")

    event_amounts = events[["old_monthly_value", "new_monthly_value"]].fillna(0)
    events["old_monthly_usd"] = event_amounts.old_monthly_value * events.fx_to_usd
    events["new_monthly_usd"] = event_amounts.new_monthly_value * events.fx_to_usd
    events["reporting_month"] = events.event_date.dt.to_period("M").dt.to_timestamp()
    subscriptions["monthly_recurring_value"] = (
        subscriptions.recurring_price
        * (1 - subscriptions.discount_pct)
        / subscriptions.billing_interval.map({"monthly": 1, "annual": 12})
        * subscriptions.fx_to_usd
    )
    today = pd.Timestamp.today().normalize()
    if events.empty:
        raise SystemExit("Production event source is empty; MRR movement cannot be validated.")
    first_month = events.event_date.min().to_period("M").to_timestamp()
    current_month = today.to_period("M").to_timestamp()
    months = pd.date_range(first_month, current_month, freq="MS")
    eligible_status = subscriptions.status.eq("active") | (
        subscriptions.status.isin(["canceled", "cancelled", "ended", "expired"])
        & subscriptions.end_date.notna()
    )

    def active_at(as_of_date):
        return subscriptions.loc[
            eligible_status
            & subscriptions.start_date.le(as_of_date)
            & (subscriptions.end_date.isna() | subscriptions.end_date.ge(as_of_date))
        ]

    events = events.sort_values("event_date")
    events_by_month = {
        month: group for month, group in events.groupby("reporting_month", sort=True)
    }
    subscription_balances = {}
    customer_balances = {}
    month_rows = []
    for month in months:
        opening_mrr = sum(subscription_balances.values())
        starting_customers = sum(value > 0.01 for value in customer_balances.values())
        new_mrr = expansion = contraction = churned_mrr = 0.0
        new_customers = lost_customers = 0

        for event in events_by_month.get(month, events.iloc[0:0]).itertuples():
            subscription_id = event.subscription_id
            customer_id = event.customer_id
            current_value = subscription_balances.get(subscription_id, 0.0)
            old_value = event.old_monthly_usd
            new_value = event.new_monthly_usd
            customer_before = customer_balances.get(customer_id, 0.0)

            if event.event_type == "new":
                if current_value > 0.01 or old_value > 0.01 or new_value <= 0:
                    raise SystemExit(
                        f"Invalid new event {event.event_id}: expected a zero opening value."
                    )
                new_mrr += new_value
            elif event.event_type in ["upgrade", "downgrade", "cancellation"]:
                if abs(current_value - old_value) > 0.01:
                    raise SystemExit(
                        f"Event {event.event_id} old value does not match the prior event "
                        f"balance for subscription {subscription_id}."
                    )
                if event.event_type == "upgrade":
                    if new_value <= old_value:
                        raise SystemExit(f"Upgrade event {event.event_id} must increase MRR.")
                    expansion += new_value - old_value
                elif event.event_type == "downgrade":
                    if new_value >= old_value:
                        raise SystemExit(f"Downgrade event {event.event_id} must decrease MRR.")
                    contraction += old_value - new_value
                else:
                    if new_value != 0:
                        raise SystemExit(
                            f"Cancellation event {event.event_id} must end at zero MRR."
                        )
                    churned_mrr += old_value

            subscription_balances[subscription_id] = new_value
            customer_after = customer_before + new_value - current_value
            if customer_after < -0.01:
                raise SystemExit(f"Events create a negative customer balance for {customer_id}.")
            customer_balances[customer_id] = max(customer_after, 0.0)
            if customer_before <= 0.01 and customer_after > 0.01:
                new_customers += 1
            elif customer_before > 0.01 and customer_after <= 0.01:
                lost_customers += 1

        bridge_closing = opening_mrr + new_mrr + expansion - contraction - churned_mrr
        closing_mrr = sum(subscription_balances.values())
        if abs(closing_mrr - bridge_closing) > 0.01:
            raise SystemExit(f"Event MRR bridge failed for {month:%Y-%m}.")
        active_customers = sum(value > 0.01 for value in customer_balances.values())
        month_rows.append({
            "reporting_month": month,
            "opening_mrr": round(opening_mrr, 2),
            "new_mrr": round(new_mrr, 2),
            "expansion_mrr": round(expansion, 2),
            "contraction_mrr": round(contraction, 2),
            "churned_mrr": round(churned_mrr, 2),
            "closing_mrr": round(closing_mrr, 2),
            "bridge_closing_mrr": round(bridge_closing, 2),
            "bridge_variance": round(closing_mrr - bridge_closing, 2),
            "source_event_new_mrr": round(new_mrr, 2),
            "source_event_expansion_mrr": round(expansion, 2),
            "source_event_contraction_mrr": round(contraction, 2),
            "source_event_churned_mrr": round(churned_mrr, 2),
            "starting_customers": starting_customers,
            "new_customers": new_customers,
            "lost_customers": lost_customers,
            "customer_churn_rate": (
                round(lost_customers / starting_customers, 6)
                if starting_customers else float("nan")
            ),
            "revenue_churn_rate": (
                round(churned_mrr / opening_mrr, 6) if opening_mrr else float("nan")
            ),
            "active_customers": active_customers,
            "active_subscriptions": sum(value > 0.01 for value in subscription_balances.values()),
        })

    kpis = pd.DataFrame(month_rows)
    kpis.to_csv(PROCESSED / "production_monthly_saas_kpis.csv", index=False)

    invalid_months = kpis.loc[kpis.bridge_variance.abs().gt(0.01), "reporting_month"]
    if not invalid_months.empty:
        failed_months = ", ".join(
            kpis.loc[invalid_months.index, [
                "reporting_month",
                "opening_mrr",
                "source_event_new_mrr",
                "source_event_expansion_mrr",
                "source_event_contraction_mrr",
                "source_event_churned_mrr",
                "closing_mrr",
                "bridge_variance",
            ]]
            .assign(reporting_month=lambda frame: frame.reporting_month.dt.strftime("%Y-%m"))
            .astype(str)
            .agg(": ".join, axis=1)
        )
        raise SystemExit(
            "Production monthly MRR failed bridge or event-source reconciliation "
            f"for: {failed_months}. See production_monthly_saas_kpis.csv."
        )

    current_source_mrr = active_at(today).monthly_recurring_value.sum()
    event_ledger_mrr = sum(subscription_balances.values())
    source_variance = round(current_source_mrr - event_ledger_mrr, 2)
    reconciliation = pd.DataFrame([{
        "as_of_date": today,
        "subscription_snapshot_mrr_usd": round(current_source_mrr, 2),
        "event_ledger_mrr_usd": round(event_ledger_mrr, 2),
        "variance_usd": source_variance,
        "status": "reconciled" if abs(source_variance) <= 0.01 else "failed",
    }])
    reconciliation.to_csv(PROCESSED / "production_source_reconciliation.csv", index=False)
    if abs(source_variance) > 0.01:
        raise SystemExit(
            "Current subscription source does not reconcile to the complete event ledger "
            f"(variance ${source_variance:.2f}). See production_source_reconciliation.csv."
        )

    customers["acquisition_month"] = customers.first_paid_date.dt.to_period("M").dt.to_timestamp()
    acquired = customers.groupby(
        ["acquisition_month", "acquisition_channel"], as_index=False
    ).customer_id.nunique().rename(columns={
        "acquisition_month": "month",
        "customer_id": "new_customers",
    })
    marketing["month"] = marketing.month.dt.to_period("M").dt.to_timestamp()
    marketing["marketing_spend_usd"] = marketing.marketing_spend * marketing.fx_to_usd
    cac = marketing.groupby(["month", "acquisition_channel"], as_index=False).agg(
        marketing_spend_usd=("marketing_spend_usd", "sum")
    ).merge(acquired, on=["month", "acquisition_channel"], how="left")
    cac["new_customers"] = cac.new_customers.fillna(0).astype(int)
    cac["cac_usd"] = cac.apply(
        lambda row: row.marketing_spend_usd / row.new_customers
        if row.new_customers else float("nan"),
        axis=1,
    )
    cac.to_csv(PROCESSED / "production_cac_by_channel.csv", index=False)

    current = active_at(today).groupby("customer_id", as_index=False).agg(
        current_mrr_usd=("monthly_recurring_value", "sum")
    )
    ltv = customers[["customer_id", "gross_margin_pct", "acquisition_channel"]].merge(
        current, on="customer_id", how="left", validate="one_to_one"
    )
    ltv["current_mrr_usd"] = ltv.current_mrr_usd.fillna(0)
    ltv["ltv_contribution_proxy"] = ltv.current_mrr_usd * ltv.gross_margin_pct
    ltv.to_csv(PROCESSED / "production_customer_ltv.csv", index=False)

    print(
        "Production metrics calculated. Monthly MRR bridges and event-source movements "
        "reconciled to subscription closing balances within $0.01; LTV output is a "
        "current-MRR contribution proxy, not "
        "observed lifetime value."
    )


if __name__ == "__main__":
    main()
