import json
from MRTD import MRTD

mrtd = MRTD()

with open(r"C:\Users\Mario Zaki\Desktop\PART 3\records_decoded.json", "r") as f:
    data = json.load(f)

records = data["records_decoded"]
encoded_output = []

for record in records:
    converted = {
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

    line1, line2 = mrtd.encode_mrz(converted)
    encoded_output.append(f"{line1};{line2}")

with open(r"C:\Users\Mario Zaki\Desktop\PART 3\records_encoded.json", "w") as f:
    json.dump(encoded_output, f, indent=2)

print("✅ records_encoded.json created successfully")