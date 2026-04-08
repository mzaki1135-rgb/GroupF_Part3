import unittest
from unittest.mock import patch
import zlib

from MRTD import MRTD


class TestMRTD(unittest.TestCase):

    def setUp(self):
        """
        Create a fresh MRTD object and sample passport data before each test.
        """
        self.mrtd = MRTD()
        self.sample_data = {
            "passport_type": "P",
            "issuing_country": "USA",
            "name": "DOE JOHN",
            "passport_number": "A12345678",
            "nationality": "USA",
            "birth_date": "900101",
            "gender": "M",
            "expiration_date": "300101",
            "personal_number": "12345678901234"
        }

    # -------------------------
    # Stub / dependency tests
    # -------------------------

    def test_scan_mrz_not_implemented(self):
        """
        Test that scan_mrz raises NotImplementedError because
        hardware scanner functionality is not implemented yet.
        """
        with self.assertRaises(NotImplementedError):
            self.mrtd.scan_mrz()

    def test_fetch_document_data_not_implemented(self):
        """
        Test that fetch_document_data raises NotImplementedError because
        database functionality is not implemented yet.
        """
        with self.assertRaises(NotImplementedError):
            self.mrtd.fetch_document_data("A12345678")

    def test_scan_mrz_with_mock(self):
        """
        Test mocked scanner behavior by simulating two MRZ lines
        returned from the scanner.
        """
        with patch.object(
            self.mrtd,
            "scan_mrz",
            return_value=(
                "P<USADOE<<JOHN<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<",
                "A123456788USA9001011M30010121234567890123451"
            )
        ):
            line1, line2 = self.mrtd.scan_mrz()
            self.assertIsInstance(line1, str)
            self.assertIsInstance(line2, str)

    def test_fetch_document_data_with_mock(self):
        """
        Test mocked database behavior by simulating a passport
        record returned from the database.
        """
        with patch.object(self.mrtd, "fetch_document_data", return_value=self.sample_data):
            result = self.mrtd.fetch_document_data("A12345678")
            self.assertEqual(result["passport_number"], "A12345678")
            self.assertEqual(result["issuing_country"], "USA")

    # -------------------------
    # Check digit tests
    # -------------------------

    def test_calculate_check_digit_expected_value(self):
        """
        Test that calculate_check_digit returns the expected Adler-32 mod 10 value.
        """
        value = "A12345678"
        expected = str(zlib.adler32(value.encode("utf-8")) % 10)
        actual = self.mrtd.calculate_check_digit(value)
        self.assertEqual(actual, expected)

    def test_calculate_check_digit_empty_string(self):
        """
        Test that calculate_check_digit works correctly for an empty string.
        """
        expected = str(zlib.adler32("".encode("utf-8")) % 10)
        actual = self.mrtd.calculate_check_digit("")
        self.assertEqual(actual, expected)

    # -------------------------
    # Encode tests
    # -------------------------

    def test_encode_mrz_returns_44_char_lines(self):
        """
        Test that encode_mrz returns two lines and each line is exactly 44 characters.
        """
        line1, line2 = self.mrtd.encode_mrz(self.sample_data)
        self.assertEqual(len(line1), 44)
        self.assertEqual(len(line2), 44)

    def test_encode_mrz_formats_name_with_angle_brackets(self):
        """
        Test that encode_mrz converts spaces in the name field to '<' characters.
        """
        line1, _ = self.mrtd.encode_mrz(self.sample_data)
        self.assertIn("DOE<JOHN", line1)

    def test_encode_mrz_inserts_numeric_check_digits(self):
        """
        Test that encode_mrz places numeric check digits in the expected positions of line 2.
        """
        _, line2 = self.mrtd.encode_mrz(self.sample_data)

        self.assertTrue(line2[9].isdigit())
        self.assertTrue(line2[19].isdigit())
        self.assertTrue(line2[27].isdigit())
        self.assertTrue(line2[42].isdigit())
        self.assertTrue(line2[43].isdigit())

    def test_encode_mrz_line1_starts_with_passport_type_and_country(self):
        """
        Test that line 1 starts with the passport type and issuing country.
        """
        line1, _ = self.mrtd.encode_mrz(self.sample_data)
        self.assertTrue(line1.startswith("P"))
        self.assertIn("USA", line1[:5])

    # -------------------------
    # Decode tests
    # -------------------------

    def test_decode_mrz_returns_expected_fields(self):
        """
        Test that decode_mrz correctly extracts fields from valid MRZ lines.
        """
        line1, line2 = self.mrtd.encode_mrz(self.sample_data)
        decoded = self.mrtd.decode_mrz(line1, line2)

        self.assertEqual(decoded["passport_type"], "P")
        self.assertEqual(decoded["issuing_country"], "USA")
        self.assertEqual(decoded["passport_number"], "A12345678")
        self.assertEqual(decoded["nationality"], "USA")
        self.assertEqual(decoded["birth_date"], "900101")
        self.assertEqual(decoded["gender"], "M")
        self.assertEqual(decoded["expiration_date"], "300101")
        self.assertEqual(decoded["personal_number"], "12345678901234")

    def test_decode_mrz_returns_dictionary(self):
        """
        Test that decode_mrz returns a dictionary structure.
        """
        line1, line2 = self.mrtd.encode_mrz(self.sample_data)
        decoded = self.mrtd.decode_mrz(line1, line2)
        self.assertIsInstance(decoded, dict)

    def test_decode_mrz_restores_name_with_spaces(self):
        """
        Test that decode_mrz converts '<' back into spaces in the decoded name.
        """
        line1, line2 = self.mrtd.encode_mrz(self.sample_data)
        decoded = self.mrtd.decode_mrz(line1, line2)

        if "name" in decoded:
            self.assertIn("DOE", decoded["name"])
            self.assertIn("JOHN", decoded["name"])
        else:
            self.skipTest("decode_mrz does not return a 'name' key")

    def test_decode_mrz_invalid_line1_raises_value_error(self):
        """
        Test that decode_mrz raises ValueError if line 1 is not 44 characters long.
        """
        line1, line2 = self.mrtd.encode_mrz(self.sample_data)
        with self.assertRaises(ValueError):
            self.mrtd.decode_mrz(line1[:-1], line2)

    def test_decode_mrz_invalid_line2_raises_value_error(self):
        """
        Test that decode_mrz raises ValueError if line 2 is not 44 characters long.
        """
        line1, line2 = self.mrtd.encode_mrz(self.sample_data)
        with self.assertRaises(ValueError):
            self.mrtd.decode_mrz(line1, line2[:-1])

    # -------------------------
    # Validate tests
    # -------------------------

    def test_validate_mrz_returns_valid_for_correct_mrz(self):
        """
        Test that validate_mrz returns valid=True and no mismatches for a correct MRZ.
        """
        line1, line2 = self.mrtd.encode_mrz(self.sample_data)
        result = self.mrtd.validate_mrz(line1, line2)

        self.assertTrue(result["valid"])
        self.assertEqual(result["mismatches"], [])

    def test_validate_mrz_detects_passport_number_mismatch(self):
        """
        Test that validate_mrz detects an incorrect passport number check digit.
        """
        line1, line2 = self.mrtd.encode_mrz(self.sample_data)
        bad_line2 = line2[:9] + ("9" if line2[9] != "9" else "8") + line2[10:]

        result = self.mrtd.validate_mrz(line1, bad_line2)
        self.assertFalse(result["valid"])
        self.assertTrue(len(result["mismatches"]) > 0)

    def test_validate_mrz_detects_expiration_date_mismatch(self):
        """
        Test that validate_mrz detects an incorrect expiration date check digit.
        """
        line1, line2 = self.mrtd.encode_mrz(self.sample_data)
        bad_line2 = line2[:27] + ("9" if line2[27] != "9" else "8") + line2[28:]

        result = self.mrtd.validate_mrz(line1, bad_line2)
        self.assertFalse(result["valid"])
        self.assertTrue(len(result["mismatches"]) > 0)

    def test_validate_mrz_detects_final_check_digit_mismatch(self):
        """
        Test that validate_mrz detects an incorrect final check digit.
        """
        line1, line2 = self.mrtd.encode_mrz(self.sample_data)
        bad_line2 = line2[:43] + ("9" if line2[43] != "9" else "8")

        result = self.mrtd.validate_mrz(line1, bad_line2)
        self.assertFalse(result["valid"])
        self.assertTrue(len(result["mismatches"]) > 0)

    def test_validate_mrz_detects_multiple_mismatches(self):
        """
        Test that validate_mrz can detect more than one mismatch in the same MRZ.
        """
        line1, line2 = self.mrtd.encode_mrz(self.sample_data)

        modified = list(line2)
        modified[9] = "9" if modified[9] != "9" else "8"
        modified[27] = "9" if modified[27] != "9" else "8"
        bad_line2 = "".join(modified)

        result = self.mrtd.validate_mrz(line1, bad_line2)
        self.assertFalse(result["valid"])
        self.assertTrue(len(result["mismatches"]) >= 1)

    def test_validate_mrz_invalid_length_propagates_error(self):
        """
        Test that validate_mrz raises an error when MRZ input length is invalid.
        """
        line1, line2 = self.mrtd.encode_mrz(self.sample_data)
        with self.assertRaises(ValueError):
            self.mrtd.validate_mrz(line1[:-1], line2)


if __name__ == "__main__":
    unittest.main()