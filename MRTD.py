"""
Hash algorithm used for check digits: Adler-32
"""

import zlib


class MRTD:

    def scan_mrz(self):      
        raise NotImplementedError("Hardware scanner not implemented yet.")

    def fetch_document_data(self, passport_number):
        raise NotImplementedError("Database function not implemented yet.")

    def calculate_check_digit(self, value):
        """
        Calculate a check digit using Adler-32.
        """
        # Step 1: Calculate the Adler-32 checksum (decimal integer)
        checksum = zlib.adler32(value.encode("utf-8"))

        # Step 2: Divide by modulus 10
        # Step 3: The remainder is the check digit
        check_digit = checksum % 10

        return str(check_digit)

    def encode_mrz(self, data):

        # Get values from input dictionary
        passport_type = data["passport_type"]
        issuing_country = data["issuing_country"]
        name = data["name"].upper().replace(" ", "<")
        passport_number = data["passport_number"]
        nationality = data["nationality"]
        birth_date = data["birth_date"]
        gender = data["gender"]
        expiration_date = data["expiration_date"]
        personal_number = data["personal_number"]

        # Build line 1 (44 characters total)
        line1 = (passport_type + issuing_country + name).ljust(44, "<")[:44]

        # Calculate check digits for individual fields
        passport_number_cd = self.calculate_check_digit(passport_number)
        birth_date_cd = self.calculate_check_digit(birth_date)
        expiration_date_cd = self.calculate_check_digit(expiration_date)
        personal_number_cd = self.calculate_check_digit(personal_number)

        # Build combined string for the final check digit
        combined_data = ( passport_number + passport_number_cd + nationality + birth_date + birth_date_cd + gender +
        expiration_date + expiration_date_cd + personal_number + personal_number_cd
        )

        # Calculate final check digit
        final_cd = self.calculate_check_digit(combined_data)

        # Build line 2 (must be exactly 44 characters)
        line2 = ( passport_number + passport_number_cd + nationality + birth_date + birth_date_cd +
        gender + expiration_date + expiration_date_cd + personal_number + personal_number_cd + final_cd
        )

        return line1, line2

    def decode_mrz(self, line1, line2):

        # Check MRZ line lengths
        if len(line1) != 44 or len(line2) != 44:
            raise ValueError("Both MRZ lines must be exactly 44 characters.")

        # Decode line 1
        passport_type = line1[0]
        issuing_country = line1[1:4]
        name = line1[4:44].replace("<", " ").strip()

        # Decode line 2
        passport_number = line2[0:9]
        passport_number_cd = line2[9]
        nationality = line2[10:13]
        birth_date = line2[13:19]
        birth_date_cd = line2[19]
        gender = line2[20]
        expiration_date = line2[21:27]
        expiration_date_cd = line2[27]
        personal_number = line2[28:42]
        personal_number_cd = line2[42]
        final_cd = line2[43]

        return {
            "passport_type": passport_type,
            "issuing_country": issuing_country,
            "name": name,
            "passport_number": passport_number,
            "passport_number_cd": passport_number_cd,
            "nationality": nationality,
            "birth_date": birth_date,
            "birth_date_cd": birth_date_cd,
            "gender": gender,
            "expiration_date": expiration_date,
            "expiration_date_cd": expiration_date_cd,
            "personal_number": personal_number,
            "personal_number_cd": personal_number_cd,
            "final_cd": final_cd
        }

    def validate_mrz(self, line1, line2):

        decoded = self.decode_mrz(line1, line2)
        mismatches = []

        # Check passport number
        expected_passport_cd = self.calculate_check_digit(decoded["passport_number"])
        if decoded["passport_number_cd"] != expected_passport_cd:
            mismatches.append("passport_number")

        # Check birth date
        expected_birth_cd = self.calculate_check_digit(decoded["birth_date"])
        if decoded["birth_date_cd"] != expected_birth_cd:
            mismatches.append("birth_date")

        # Check expiration date
        expected_expiration_cd = self.calculate_check_digit(decoded["expiration_date"])
        if decoded["expiration_date_cd"] != expected_expiration_cd:
            mismatches.append("expiration_date")

        # Check personal number
        expected_personal_cd = self.calculate_check_digit(decoded["personal_number"])
        if decoded["personal_number_cd"] != expected_personal_cd:
            mismatches.append("personal_number")

        # Rebuild combined string for final check digit
        combined_data = (
            decoded["passport_number"] +
            decoded["passport_number_cd"] +
            decoded["nationality"] +
            decoded["birth_date"] +
            decoded["birth_date_cd"] +
            decoded["gender"] +
            decoded["expiration_date"] +
            decoded["expiration_date_cd"] +
            decoded["personal_number"] +
            decoded["personal_number_cd"]
        )

        expected_final_cd = self.calculate_check_digit(combined_data)
        if decoded["final_cd"] != expected_final_cd:
            mismatches.append("final_check_digit")

        return {
            "valid": len(mismatches) == 0,
            "mismatches": mismatches
        }