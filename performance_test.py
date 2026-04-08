
import json
import time
import csv
from MRTD import MRTD

mrtd = MRTD()

with open(r"C:\Users\Mario Zaki\Desktop\PART 3\records_decoded.json", "r") as f:
    data = json.load(f)

records = data["records_decoded"]

def convert_record(record):
    return {
        "passport_type": "P",
        "issuing_country": record["line1"]["issuing_country"],
        "name": record["line1"]["last_name"] + " " + record["line1"]["given_name"],
        "passport_number": record["line2"]["passport_number"],
        "nationality": record["line2"]["country_code"],
        "birth_date": record["line2"]["birth_date"],
        "gender": record["line2"]["sex"],
        "expiration_date": record["line2"]["expiration_date"],
        "personal_number": record["line2"]["personal_number"].ljust(14, "<")[:14]
    }

# -------- ENCODE --------
def measure_encode(subset, with_tests=False):
    start = time.perf_counter()

    for record in subset:
        converted = convert_record(record)
        line1, line2 = mrtd.encode_mrz(converted)

        if with_tests:
            assert len(line1) == 44
            assert len(line2) == 44

    end = time.perf_counter()
    return end - start

# -------- DECODE --------
def measure_decode(subset, with_tests=False):
    start = time.perf_counter()

    for record in subset:
        converted = convert_record(record)
        line1, line2 = mrtd.encode_mrz(converted)

        decoded = mrtd.decode_mrz(line1, line2)

        if with_tests:
            assert isinstance(decoded, dict)
            assert decoded["passport_number"] == converted["passport_number"]

    end = time.perf_counter()
    return end - start


sizes = [100] + list(range(1000, 10001, 1000))
results = []

for n in sizes:
    subset = records[:n]

    enc_no_test = measure_encode(subset, False)
    enc_test = measure_encode(subset, True)

    dec_no_test = measure_decode(subset, False)
    dec_test = measure_decode(subset, True)

    results.append([n, enc_test, enc_no_test, dec_test, dec_no_test])

    print(f"Done: {n}")

# -------- SAVE CSV --------
with open(r"C:\Users\Mario Zaki\Desktop\PART 3\performance_results.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "#_input",
        "enc_with_test_s",
        "enc_no_test_s",
        "dec_with_test_s",
        "dec_no_test_s"
    ])
    writer.writerows(results)

print("✅ performance_results.csv created successfully")