import unittest

from validation import parse_vehicle_input


class VehicleInputTests(unittest.TestCase):
    def setUp(self):
        self.valid_form = {
            "mpg": "25.5",
            "cylinders": "6",
            "displacement": "200",
            "acceleration": "15.2",
            "model_year": "1980",
        }

    def test_parses_valid_input(self):
        data = parse_vehicle_input(self.valid_form)

        self.assertEqual(data["cylinders"], 6)
        self.assertEqual(data["mpg"], 25.5)
        self.assertEqual(data["model_year"], 1980)

    def test_rejects_missing_fields(self):
        form = self.valid_form.copy()
        del form["mpg"]

        with self.assertRaisesRegex(ValueError, "قيم رقمية"):
            parse_vehicle_input(form)

    def test_rejects_values_outside_supported_ranges(self):
        for field, value in {
            "mpg": "9",
            "cylinders": "9",
            "displacement": "501",
            "acceleration": "7",
            "model_year": "1983",
        }.items():
            with self.subTest(field=field):
                form = self.valid_form | {field: value}
                with self.assertRaises(ValueError):
                    parse_vehicle_input(form)


if __name__ == "__main__":
    unittest.main()
