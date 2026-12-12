"""Export the decision metrics, retaining failed equilibrium checks."""
from pathlib import Path
import json
import sys
from audit import write

def summarize(work):
    rows = []
    for path in sorted(work.glob("deployed-20-*.json")):
        run = json.loads(path.read_text())
        name = path.stem[len("deployed-20-"):]
        values = run["members"]
        residual, combo = max((abs(v),k) for k,vv in run["force_balance_residual_lb_pynite_xyz"].items() for v in vv)
        peak = max(values,key=lambda m: values[m]["dcr"])
        row = dict(test=name,order=2 if run["second_order"] else 1,
                   residual_lb=round(residual,6),residual_case=combo,
                   force_check="FLAG" if residual >= .2 else "within",
                   peak_member=peak,peak_ratio=round(values[peak]["dcr"],4),
                   B1A_sag_in=-run["deflection"]["B-1A"]["S2 D+L"]["defl_in"],
                   B1A_span_over_sag=int(run["deflection"]["B-1A"]["S2 D+L"]["ratio"]),
                   W4_uplift_lb=run["reactions"]["W4.base"]["max_uplift"],
                   W4_shear_lb=run["reactions"]["W4.base"]["max_shear"],
                   weight_seismic_lb=run["seismic"]["seismic_weight_lb"],
                   base_shear_lb=run["seismic"]["base_shear_lb"],
                   wind_up_WX_plus_pi_lb=run["applied"]["WX+.pi"]["fy"],
                   wind_top_in=max(v["drift_in"] for v in run["drift"].values()),
                   elastic_factor=round(min(run["elastic_buckling_factors"].values()),4)
                       if "elastic_buckling_factors" in run else "")
        row.update({m:round(values[m]["dcr"],4) for m in
                    ["BWI","B-1A","B-2","W3","N2","E.top","W.rear.brace","Cross W girder","Cross E girder","R-W4"]})
        rows.append(row)
    lookup = {row["test"]:row for row in rows}
    assert {"baseline","reference_linear","floor_wind_off","runway_pins","brace_pins",
            "through_BWI","split_BWI","storage_mass"} <= lookup.keys()
    for row in rows:
        if row["force_check"]=="FLAG":
            assert lookup[row["test"]+"-linear"]["force_check"]=="within"
    write("sensitivity.csv",rows)
    return lookup

if __name__ == "__main__":
    summarize(Path(sys.argv[1]))
