from pathlib import Path
import pandas as pd 
import numpy as np
from tqdm.auto import tqdm

# -----------------------------
# Paths
# -----------------------------
PHM_TEST_ROOT = Path(r"<path\to\PHM_Beijing_2024_dataset\Test\Test>")
BJTU_ROOT = Path(r"<path\to\BJTU_RAO_Bogie_Dataset>")
LABEL_FILE = Path(__file__).resolve().parents[1] / "mapping" / "PHM_true_labels.csv"
SAVE_FILE = Path(__file__).resolve().parents[1] / "mapping" / "PHM_to_BJTU_mapping.csv"

component = "motor"
find_mislabel = False #look for potential mislabels 

# Load existing mappings, or start empty
if SAVE_FILE.exists():
    save_file = pd.read_csv(SAVE_FILE)
else:
    save_file = pd.DataFrame(
        columns=["PHM Sample", "Label", "BJTU Sample", "Start", "End"]
    )

# -----------------------------
# Load labels
# -----------------------------
labels = pd.read_csv(LABEL_FILE)

# make lookup:
# Sample Number -> Label
label_map = dict(
    zip(
        labels["Sample Number"].astype(int),
        labels["Label"]
    )
)


def load_signal(csv_file):
    """
    Load first column of CSV.
    Keeps header.
    """
    return pd.read_csv(csv_file).iloc[:, 0].to_numpy(dtype=np.float64)


def find_segment(big, small):
    """
    Exact contiguous match.
    """
    if len(small) > len(big):
        return None

    candidates = np.where(big == small[0])[0]

    for start in candidates:
        end = start + len(small)

        if end <= len(big):
            if np.array_equal(big[start:end], small):
                return start
                
            #if np.allclose(big[start:end], small, rtol=1e-6, atol=1e-9):
            #    return start


    return None


def find_segment_certain_windows(big, small):

    # Based on previous results, most signals start in either 0 or 338000
    for center in [0, 338000]:

        for start in range(center - 2, center + 3):

            if start < 0:
                continue

            end = start + len(small)

            if end > len(big):
                continue

            if np.array_equal(big[start:end], small):
                return start

    return None


# -----------------------------
# Search
# -----------------------------
results = []


for sample_folder in sorted(PHM_TEST_ROOT.glob("Sample*")):

    sample_number = int(
        sample_folder.name.replace("Sample", "")
    )

    if sample_number not in label_map:
        print("No label:", sample_number)
        continue

    # Skip if already found match previously
    mapped_samples = set(save_file["PHM Sample"].astype(int))

    # Inside loop
    if sample_number in mapped_samples:
        print("Already mapped, skipping:", sample_number)
        continue

    label = label_map[sample_number]

    phm_file = sample_folder / f"data_{component}.csv"

    if not phm_file.exists():
        print("Missing:", phm_file)
        continue


    print("\nPHM Sample:", sample_number)
    print("Label:", label)

    phm_signal = load_signal(phm_file)


    # BJTU folder from label
    bjtu_label_folder = BJTU_ROOT / label

    if not bjtu_label_folder.exists():
        print("Missing BJTU folder:", bjtu_label_folder)
        continue


    found = False


    # Search only matching label folder
    for bjtu_file in bjtu_label_folder.rglob(f"data_{component}*.csv"):


        bjtu_signal = load_signal(bjtu_file)

        pos = find_segment(
            bjtu_signal,
            phm_signal
        )
        
        if pos is not None:

            print("Match Found!!!")
            print("BJTU:", bjtu_file)
            print("Start:", pos)


            results.append({
                "PHM Sample": sample_number,
                "Label": label,
                "BJTU Sample": str(bjtu_file.parent.name),
                "Start": pos,
                "End": pos + len(phm_signal)-1
            })

            found = True
            break
            
    if not found and find_mislabel:

        print("No match under label:", label)
        print("Searching entire BJTU...")

        for bjtu_file in tqdm(BJTU_ROOT.rglob(f"data_{component}*.csv")):

            bjtu_signal = load_signal(bjtu_file)

            pos = find_segment(bjtu_signal, phm_signal)

            if pos is not None:

                print("\n***** POSSIBLE MISLABEL *****")
                print("PHM Sample :", sample_number)
                print("Expected   :", label)
                print("Found in   :", bjtu_file.parent.parent.name)
                print("BJTU File  :", bjtu_file)
                print("Start      :", pos)

                found = True
                break
    
    if not found:
        print("NO MATCH")


# -----------------------------
# Save mapping
# -----------------------------
new_results = pd.DataFrame(results)

combined = pd.concat(
    [save_file, new_results],
    ignore_index=True
)

combined = combined.drop_duplicates(
    subset=["PHM Sample"],
    keep="first"
)

SAVE_FILE.parent.mkdir(parents=True, exist_ok=True)
combined.to_csv(SAVE_FILE, index=False)

print("\nDone.")
print("Saved to:", SAVE_FILE)


