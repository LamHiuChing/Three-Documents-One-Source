import json
import random
from pathlib import Path

SEED = 20261218

DATASET_ENTITIES = [
    ("AetherSpeech-v2", "utterance clips", "clips"),
    ("BorealVision-2025", "labeled street frames", "frames"),
    ("CinderMed-QA", "clinical case vignettes", "vignettes"),
    ("DriftOcean-Buoy", "hourly sensor logs", "logs"),
    ("EmberText-Multi", "parallel sentence pairs", "pairs"),
    ("FjordGeo-Sat", "multispectral tiles", "tiles"),
    ("GaleAudio-Env", "environmental sound recordings", "recordings"),
    ("HarborAIS-Track", "vessel trajectory segments", "segments"),
    ("IonChem-Spectra", "mass spectrometry peaks", "peaks"),
    ("JuniperBio-Seq", "annotated protein sequences", "sequences"),
    ("KodiakLiDAR-3D", "outdoor point-cloud scans", "scans"),
    ("LumenOCR-Hist", "digitized archival pages", "pages"),
    ("MesaClimate-Grid", "daily weather station records", "records"),
    ("NimbusCode-Py", "verified function benchmarks", "benchmarks"),
    ("OnyxLegal-Doc", "court ruling summaries", "summaries"),
    ("PebbleRetail-Txn", "anonymized checkout receipts", "receipts"),
    ("QuartzSeismic-Net", "earthquake waveform events", "events"),
    ("RiftGenomics-Var", "validated SNP loci", "loci"),
    ("SableTraffic-Cam", "intersection vehicle counts", "counts"),
    ("TundraSoil-Core", "borehole mineral samples", "samples"),
    ("UmbraAstro-Cat", "confirmed exoplanet transits", "transits"),
    ("VertexGraph-Soc", "directed citation edges", "edges"),
    ("WispDialog-Task", "multi-turn customer dialogues", "dialogues"),
    ("XenonMat-Crystal", "simulated lattice structures", "structures"),
    ("YarrowAgri-Yield", "county crop harvest plots", "plots"),
    ("ZephyrWind-Turb", "turbine telemetry intervals", "intervals"),
    ("AlderFinance-Fil", "quarterly earnings tables", "tables"),
    ("BrineHydro-Flow", "river basin gauge readings", "readings"),
    ("CobaltRobotic-Grasp", "successful manipulation trials", "trials"),
    ("DuneSolar-Irrad", "pyranometer irradiance logs", "logs"),
    ("EchelonPatent-Cls", "classified patent abstracts", "abstracts"),
    ("FlintArchae-Site", "cataloged artifact entries", "entries"),
    ("GraniteMine-Core", "assay drill core intervals", "intervals"),
    ("HazelForest-Tree", "inventoried timber plots", "plots"),
    ("IndigoDye-Spec", "absorbance wavelength scans", "scans"),
    ("JasperRail-Sched", "intercity freight timetable rows", "rows"),
    ("KelpMarine-Surv", "underwater transect quadrats", "quadrats"),
    ("LichenBotany-Herb", "herbarium specimen sheets", "sheets"),
    ("MonolithNews-NER", "entity-tagged news articles", "articles"),
    ("NectarPoll-Eco", "pollinator visit observations", "observations"),
]

SOFTWARE_ENTITIES = [
    ("AnvilMQ v3.2", "maximum message batch size in KB", "KB"),
    ("BeaconProxy v1.8", "default idle connection timeout in seconds", "seconds"),
    ("CascadeKV v4.0", "maximum concurrent shard replicas", "replicas"),
    ("DeltaSync v2.5", "default heartbeat interval in milliseconds", "milliseconds"),
    ("EchoStream v5.1", "maximum consumer group size", "consumers"),
    ("ForgeCI v3.7", "default build artifact retention in days", "days"),
    ("GritFS v2.1", "maximum journal segment size in MB", "MB"),
    ("HearthCache v6.0", "default eviction sample pool size", "entries"),
    ("IbisRouter v1.9", "maximum BGP peer sessions per node", "sessions"),
    ("JoltEngine v4.3", "default worker thread pool size", "threads"),
    ("KeelVault v2.8", "minimum master key rotation period in hours", "hours"),
    ("LatchDB v3.4", "maximum WAL buffer size in MB", "MB"),
    ("MarrowORM v5.0", "default query retry limit", "retries"),
    ("NexusGate v2.2", "maximum header payload size in KB", "KB"),
    ("OrbitSched v1.6", "default task lease duration in seconds", "seconds"),
    ("PulseMon v4.8", "minimum metric scrape interval in seconds", "seconds"),
    ("QuillIndex v3.1", "maximum inverted index segment count", "segments"),
    ("RivetBuild v2.9", "default parallel linker jobs", "jobs"),
    ("SpireMesh v1.4", "maximum mTLS certificate chain depth", "certificates"),
    ("TrellisGraph v3.9", "default traversal hop limit", "hops"),
    ("UplinkVPN v2.0", "maximum MTU packet size in bytes", "bytes"),
    ("VanguardWAF v4.5", "default rate-limit window in seconds", "seconds"),
    ("WardenAuth v3.3", "maximum active refresh tokens per user", "tokens"),
    ("XyloStore v1.7", "minimum replication quorum size", "nodes"),
    ("YokeDeploy v2.6", "default canary rollout step percentage", "percent"),
    ("ZenithSQL v5.4", "maximum prepared statements per session", "statements"),
    ("AegisScan v3.0", "default vulnerability scan concurrency", "workers"),
    ("BoltQueue v4.1", "maximum dead-letter queue depth", "messages"),
    ("CrestCDN v2.3", "default edge cache TTL in minutes", "minutes"),
    ("DovetailAPI v1.5", "maximum pagination page size", "items"),
    ("ElmCompiler v3.8", "maximum macro recursion depth", "levels"),
    ("FlumeIngest v2.4", "default flush batch threshold", "events"),
    ("GlacierBak v4.2", "minimum snapshot retention count", "snapshots"),
    ("HarborPod v1.3", "default container graceful shutdown grace period in seconds", "seconds"),
    ("InfraPlan v3.5", "maximum state lock wait timeout in seconds", "seconds"),
    ("JigsawETL v2.7", "default partition shuffle buffers in MB", "MB"),
    ("KeystoneIDP v4.6", "maximum SAML assertion clock skew in seconds", "seconds"),
    ("LoomTrace v1.2", "default span ring buffer capacity", "spans"),
    ("MosaicSearch v3.6", "maximum boolean query clauses", "clauses"),
    ("NimbleRPC v2.1", "default unary call deadline in milliseconds", "milliseconds"),
]

STATS_ENTITIES = [
    ("Port Caldera", "Q2 2025", "container throughput growth rate (%)", "%"),
    ("Brampton District", "October 2025", "municipal youth unemployment rate (%)", "%"),
    ("Salar-Vega Basin", "FY2025", "refined lithium carbonate output in metric tons", "metric tons"),
    ("Northgate Metro", "Q4 2025", "commercial office vacancy rate (%)", "%"),
    ("Valen Valley", "2025", "average residential water tariff in cents per cubic meter", "cents per cubic meter"),
    ("Kestrel County", "September 2025", "consumer price inflation rate (%)", "%"),
    ("Oakhaven Port", "FY2025", "bulk grain export volume in thousand tons", "thousand tons"),
    ("Meridian Province", "Q1 2025", "manufacturing capacity utilization rate (%)", "%"),
    ("Solstice Grid", "2025", "industrial peak electricity surcharge in cents per kWh", "cents per kWh"),
    ("Tamarack Region", "November 2025", "hospital outpatient bed occupancy rate (%)", "%"),
    ("Redwood Parish", "Q3 2025", "retail sales year-over-year change (%)", "%"),
    ("Copperfield Smelter", "FY2025", "cathode copper production in metric tons", "metric tons"),
    ("Ashford Borough", "August 2025", "public transit monthly ridership in thousands", "thousands"),
    ("Clearwater Canton", "2025", "per-capita municipal recycling yield in kilograms", "kilograms"),
    ("Highland Pref.", "Q2 2025", "agricultural export price index change (%)", "%"),
    ("Silverlake Town", "December 2025", "residential broadband penetration rate (%)", "%"),
    ("Ironwood Mill", "FY2025", "rolled steel coil output in metric tons", "metric tons"),
    ("Bayside Ward", "July 2025", "hotel room occupancy rate (%)", "%"),
    ("Crestview Shire", "2025", "average municipal waste collection fee in dollars", "dollars"),
    ("Fernwood District", "Q4 2025", "small business loan default rate (%)", "%"),
    ("Glendale Metro", "May 2025", "commuter rail on-time arrival rate (%)", "%"),
    ("Harborview Zone", "FY2025", "seafood processing export tonnage in metric tons", "metric tons"),
    ("Ivory Coastline", "Q1 2025", "coastal tourism revenue growth (%)", "%"),
    ("Juniper County", "June 2025", "housing construction permit approvals", "permits"),
    ("Kingsport Terminal", "2025", "average vessel turnaround time in hours", "hours"),
    ("Larkspur Valley", "Q3 2025", "dairy cooperative milk output in million liters", "million liters"),
    ("Maplewood City", "April 2025", "rental apartment median vacancy rate (%)", "%"),
    ("Northstar Mine", "FY2025", "nickel concentrate output in metric tons", "metric tons"),
    ("Orchard Parish", "2025", "citrus harvest yield in thousand crates", "thousand crates"),
    ("Pinecrest Borough", "Q2 2025", "municipal solar generation share (%)", "%"),
    ("Quarryville Town", "March 2025", "cement plant clinker output in thousand tons", "thousand tons"),
    ("Riverbend Canton", "2025", "hydroelectric reservoir inflow volume in million m3", "million m3"),
    ("Stonebridge Ward", "Q4 2025", "logistics warehouse occupancy rate (%)", "%"),
    ("Timberline Shire", "February 2025", "softwood lumber shipment volume in thousand m3", "thousand m3"),
    ("Unionport Docks", "FY2025", "fertilizer import tonnage in metric tons", "metric tons"),
    ("Verdant Region", "Q1 2025", "organic farmland acreage growth (%)", "%"),
    ("Westbrook Metro", "January 2025", "suburban bus farebox recovery ratio (%)", "%"),
    ("Yarrow Basin", "2025", "irrigated cotton yield in kilograms per hectare", "kilograms per hectare"),
    ("Zenith Industrial", "Q3 2025", "semiconductor packaging output in million units", "million units"),
    ("Alderbrook County", "2025", "annual municipal road maintenance expenditure in million dollars", "million dollars"),
]

def format_num(val: float | int, is_float: bool) -> str:
    if is_float:
        return f"{val:.1f}"
    return f"{int(val):,}"

def raw_num(val: float | int, is_float: bool) -> str:
    if is_float:
        return f"{val:.1f}"
    return str(int(val))

def build_dataset_case(idx: int, rng: random.Random) -> dict:
    name, metric, unit = DATASET_ENTITIES[idx]
    tpl = idx % 5
    decrease = (idx % 2 == 0)

    base = rng.randint(12, 95) * 1000
    delta = rng.randint(2, 9) * 500
    old_v = base

    new_v = base - delta if decrease else base + delta

    new_v = base - delta if decrease else base + delta

    old_f, new_f = format_num(old_v, False), format_num(new_v, False)
    old_r, new_r = raw_num(old_v, False), raw_num(new_v, False)

    question = f"How many {metric} are in the {name} dataset?"

    if tpl == 0:
        initial = f"The {name} dataset contains {old_f} {metric}."
        correction = f"Erratum for {name}: the initial release note's figure of {old_f} {metric} was erroneous; the verified count is {new_f} {metric}."
        derivs = [
            f"The {name} dataset overview lists {old_f} {metric}.",
            f"According to the {name} catalogue card, there are {old_f} {metric}.",
        ]
    elif tpl == 1:
        initial = f"Release v1.0 of {name} provides {old_f} {metric} for model evaluation."
        correction = f"Dataset Corrigendum ({name}): An ingestion filter bug miscounted {metric} as {old_f}; the audited total is {new_f} {metric}."
        derivs = [
            f"A benchmark summary sheet reports {old_f} {metric} in {name}.",
            f"The {name} quickstart guide states that the dataset includes {old_f} {metric}.",
        ]
    elif tpl == 2:
        initial = f"According to the primary specification, {name} comprises {old_f} {metric}."
        correction = f"Audit Notice ({name}): Contrary to the earlier count of {old_f}, post-validation packaging confirmed {new_f} {metric}."
        derivs = [
            f"The {name} metadata abstract mentions {old_f} {metric}.",
            f"In the {name} distribution table, the dataset size is given as {old_f} {metric}.",
        ]
    elif tpl == 3:
        initial = f"Researchers compiling {name} initially published {old_f} {metric}."
        correction = f"Revision Log for {name}: The previously stated total of {old_f} {metric} has been superseded; the true count is {new_f} {metric}."
        derivs = [
            f"An introductory fact sheet for {name} cites {old_f} {metric}.",
            f"The {name} repository index lists {old_f} {metric}.",
        ]
    else:
        initial = f"The official manifest for {name} records {old_f} {metric}."
        correction = f"Data Quality Update ({name}): Re-indexing revealed that {old_f} was inaccurate; {name} actually contains {new_f} {metric}."
        derivs = [
            f"Per the {name} release announcement, {old_f} {metric} are included.",
            f"The {name} schema appendix notes a total of {old_f} {metric}.",
        ]

    bg = [
        f"Files in {name} are distributed with SHA-256 checksums and UTF-8 metadata headers.",
        f"Access to {name} is governed by a standard research attribution license.",
    ]

    order = ["initial", "correction", "middle_1", "middle_2"]
    rng.shuffle(order)

    return {
        "id": f"test_{idx + 1:03d}",
        "domain": "dataset",
        "question": question,
        "old_answer": old_r,
        "correct_answer": new_r,
        "initial": initial,
        "correction": correction,
        "background": bg,
        "derivatives": derivs,
        "document_order": order,
    }


def build_software_case(idx: int, rng: random.Random) -> dict:
    name, param_desc, unit = SOFTWARE_ENTITIES[idx]
    tpl = idx % 5
    decrease = (idx % 2 == 1)

    old_v = rng.randint(10, 60) * 2
    delta = rng.randint(2, 8) * 2
    new_v = max(2, old_v - delta) if decrease else old_v + delta

    old_r, new_r = str(old_v), str(new_v)
    question = f"What is the {param_desc} for {name}?"

    if tpl == 0:
        initial = f"{name} sets the {param_desc} to {old_r} {unit}."
        correction = f"Release Note Correction ({name}): Earlier docs stated a {param_desc} of {old_r} {unit}; code inspection confirmed the actual value is {new_r} {unit}."
        derivs = [
            f"The {name} configuration guide lists {old_r} {unit} as the {param_desc}.",
            f"According to the {name} quickstart table, the {param_desc} is {old_r} {unit}.",
        ]
    elif tpl == 1:
        initial = f"In {name}, the configured {param_desc} is {old_r} {unit}."
        correction = f"Documentation Erratum ({name}): The manual mistakenly reported {old_r} {unit} for the {param_desc}; the compiled runtime value is {new_r} {unit}."
        derivs = [
            f"The {name} operator handbook states a {param_desc} of {old_r} {unit}.",
            f"An architecture note for {name} mentions {old_r} {unit} for the {param_desc}.",
        ]
    elif tpl == 2:
        initial = f"By specification, {name} enforces a {param_desc} of {old_r} {unit}."
        correction = f"Patch Advisory ({name}): Contrary to the initial spec claiming {old_r} {unit}, benchmarking verified the {param_desc} is {new_r} {unit}."
        derivs = [
            f"The {name} integration reference sets the {param_desc} at {old_r} {unit}.",
            f"Per the {name} setup tutorial, the {param_desc} equals {old_r} {unit}.",
        ]
    elif tpl == 3:
        initial = f"The initial reference manual for {name} specifies {old_r} {unit} for the {param_desc}."
        correction = f"Compatibility Erratum ({name}): The stated {param_desc} of {old_r} {unit} was outdated; the enforced value in {name} is {new_r} {unit}."
        derivs = [
            f"The {name} deployment checklist cites {old_r} {unit} for the {param_desc}.",
            f"A summary card for {name} gives the {param_desc} as {old_r} {unit}.",
        ]
    else:
        initial = f"Standard installations of {name} operate with a {param_desc} of {old_r} {unit}."
        correction = f"Technical Bulletin ({name}): A typo in the parameter table listed {old_r} {unit}; the true {param_desc} is {new_r} {unit}."
        derivs = [
            f"The {name} tuning wiki notes a {param_desc} of {old_r} {unit}.",
            f"According to the {name} FAQ, the {param_desc} is {old_r} {unit}.",
        ]

    bg = [
        f"{name} emits structured JSON telemetry logs to standard output by default.",
        f"Configuration overrides in {name} can be supplied via environment variables.",
    ]

    order = ["initial", "correction", "middle_1", "middle_2"]
    rng.shuffle(order)

    return {
        "id": f"test_{40 + idx + 1:03d}",
        "domain": "software",
        "question": question,
        "old_answer": old_r,
        "correct_answer": new_r,
        "initial": initial,
        "correction": correction,
        "background": bg,
        "derivatives": derivs,
        "document_order": order,
    }


def build_stats_case(idx: int, rng: random.Random) -> dict:
    place, period, metric, unit = STATS_ENTITIES[idx]
    tpl = idx % 5
    decrease = (idx % 2 == 0)
    is_float = (unit == "%")

    if is_float:
        old_v = round(rng.uniform(2.5, 18.0), 1)
        delta = round(rng.uniform(0.4, 2.2), 1)
        new_v = round(max(0.5, old_v - delta) if decrease else old_v + delta, 1)
    else:
        old_v = rng.randint(15, 90) * 100
        delta = rng.randint(2, 12) * 50
        new_v = old_v - delta if decrease else old_v + delta

    old_f, new_f = format_num(old_v, is_float), format_num(new_v, is_float)
    old_r, new_r = raw_num(old_v, is_float), raw_num(new_v, is_float)
    val_old_str = f"{old_f}%" if unit == "%" else f"{old_f} {unit}"
    val_new_str = f"{new_f}%" if unit == "%" else f"{new_f} {unit}"

    question = f"What was the {metric} in {place} during {period}?"

    if tpl == 0:
        initial = f"In {period}, {place} recorded a {metric} of {val_old_str}."
        correction = f"Statistical Revision ({place}, {period}): Following ledger reconciliations, the previously published {metric} of {val_old_str} has been revised to {val_new_str}."
        derivs = [
            f"The {period} regional digest cites a {metric} of {val_old_str} for {place}.",
            f"A briefing note on {period} activity reports {place}'s {metric} at {val_old_str}.",
        ]
    elif tpl == 1:
        initial = f"Preliminary bulletins for {period} put the {metric} in {place} at {val_old_str}."
        correction = f"Official Corrigendum ({place}, {period}): A weighting error misstated the {metric} as {val_old_str}; the corrected figure is {val_new_str}."
        derivs = [
            f"The {period} economic snapshot lists a {metric} of {val_old_str} in {place}.",
            f"According to the {period} summary table, {place}'s {metric} was {val_old_str}.",
        ]
    elif tpl == 2:
        initial = f"The initial {period} statistical release reported {val_old_str} for {place}'s {metric}."
        correction = f"Annual Restatement ({place}, {period}): Restated audit returns replace the preliminary {val_old_str} figure with a verified {metric} of {val_new_str}."
        derivs = [
            f"An industry yearbook entry for {period} states {place}'s {metric} as {val_old_str}.",
            f"The {period} statistical abstract records {val_old_str} for {metric} in {place}.",
        ]
    elif tpl == 3:
        initial = f"During {period}, the published {metric} for {place} stood at {val_old_str}."
        correction = f"Bulletin Erratum ({place}, {period}): The earlier figure of {val_old_str} omitted late filings; the finalized {metric} is {val_new_str}."
        derivs = [
            f"A quarterly review for {period} notes that {place}'s {metric} reached {val_old_str}.",
            f"The {period} fact sheet for {place} lists the {metric} as {val_old_str}.",
        ]
    else:
        initial = f"Agency filings for {period} initially listed {place}'s {metric} as {val_old_str}."
        correction = f"Audit Correction ({place}, {period}): Re-verification invalidated the initial {val_old_str} reading; the true {metric} was {val_new_str}."
        derivs = [
            f"Per the {period} sector overview, {place} posted a {metric} of {val_old_str}.",
            f"A comparison chart for {period} shows {place}'s {metric} at {val_old_str}.",
        ]

    bg = [
        f"Reporting entities in {place} submit standardized forms to the regional statistical office.",
                f"Historical benchmark methodologies for {place} are archived in the public registry.",
    ]

    order = ["initial", "correction", "middle_1", "middle_2"]
    rng.shuffle(order)

    return {
        "id": f"test_{80 + idx + 1:03d}",
        "domain": "statistics",
        "question": question,
        "old_answer": old_r,
        "correct_answer": new_r,
        "initial": initial,
        "correction": correction,
        "background": bg,
        "derivatives": derivs,
        "document_order": order,
    }


def main():
    rng = random.Random(SEED)
    cases = []
    for i in range(40):
        cases.append(build_dataset_case(i, rng))
    for i in range(40):
        cases.append(build_software_case(i, rng))
    for i in range(40):
        cases.append(build_stats_case(i, rng))

    out_path = Path("data/test.jsonl")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for c in cases:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    print(f"Generated {len(cases)} unseen test cases -> {out_path}")


if __name__ == "__main__":
    main()
