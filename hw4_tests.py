"""Tests for the Assignment 4 command parser."""

import unittest

from data import CountyDemographics
from hw4 import execute_operation, parse_operation


class ParseOperationTests(unittest.TestCase):
    def test_blank_line_is_ignored(self) -> None:
        self.assertIsNone(parse_operation("  \n"))

    def test_trim_around_fields_not_inside(self) -> None:
        self.assertEqual(
            parse_operation(" filter-gt : Education.High School or Higher : 80.5 "),
            ("filter-gt", "Education.High School or Higher", 80.5),
        )

    def test_bad_commands_raise_value_error(self) -> None:
        examples = [
            "nonesuch", "display:extra", "filter-state: ",
            "percent:unknown", "filter-lt:Education.High School or Higher:nope",
            "filter-gt:Education.High School or Higher:nan",
        ]
        for line in examples:
            with self.subTest(line=line):
                with self.assertRaises(ValueError):
                    parse_operation(line)

    def test_nonmatching_state_is_not_a_parse_error(self) -> None:
        self.assertEqual(parse_operation("filter-state:ZZ"), ("filter-state", "ZZ", 0.0))



class ExecuteOperationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.small = CountyDemographics({}, "Small", {"High School or Higher": 80},
            {}, {"Persons Below Poverty Level": 50}, {"2014 Population": 100}, "CA")
        self.big = CountyDemographics({}, "Big", {"High School or Higher": 90},
            {}, {"Persons Below Poverty Level": 10}, {"2014 Population": 900}, "CA")
        self.other = CountyDemographics({}, "Other", {"High School or Higher": 99},
            {}, {"Persons Below Poverty Level": 20}, {"2014 Population": 500}, "NV")
        self.counties = [self.small, self.big, self.other]

    def test_filters_chain_without_modifying_input(self) -> None:
        california, _ = execute_operation(self.counties, ("filter-state", "CA", 0.0))
        result, _ = execute_operation(
            california, ("filter-gt", "Education.High School or Higher", 80.0))
        self.assertEqual(result, [self.big])
        self.assertEqual(self.counties, [self.small, self.big, self.other])

    def test_strict_less_than_excludes_equal(self) -> None:
        result, _ = execute_operation(
            self.counties, ("filter-lt", "Education.High School or Higher", 80.0))
        self.assertEqual(result, [])

    def test_weighted_poverty_rate_keeps_current_list(self) -> None:
        california = [self.small, self.big]
        result, output = execute_operation(
            california, ("percent", "Income.Persons Below Poverty Level", 0.0))
        self.assertIs(result, california)
        self.assertAlmostEqual(float(output[0].split(": ")[1]), 14.0)

    def test_empty_population_is_zero_but_percent_is_undefined(self) -> None:
        result, output = execute_operation([], ("population-total", "", 0.0))
        self.assertEqual(result, [])
        self.assertEqual(output, ["2014 population: 0"])
        with self.assertRaisesRegex(ValueError, "undefined"):
            execute_operation([], ("percent", "Income.Persons Below Poverty Level", 0.0))


if __name__ == "__main__":
    unittest.main()


