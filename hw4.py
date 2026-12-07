"""Command-line operations parser for the county demographics project."""

import sys
from math import isfinite

import build_data
import hw3
from data import CountyDemographics

FIELDS = {
    "Education.Bachelor's Degree or Higher",
    "Education.High School or Higher",
    "Ethnicities.American Indian and Alaska Native Alone",
    "Ethnicities.Asian Alone",
    "Ethnicities.Black Alone",
    "Ethnicities.Hispanic or Latino",
    "Ethnicities.Native Hawaiian and Other Pacific Islander Alone",
    "Ethnicities.Two or More Races",
    "Ethnicities.White Alone",
    "Ethnicities.White Alone, not Hispanic or Latino",
    "Income.Persons Below Poverty Level",
}

ARG_COUNTS = {
    "display": 0,
    "filter-state": 1,
    "filter-gt": 2,
    "filter-lt": 2,
    "population-total": 0,
    "population": 1,
    "percent": 1,
}


# Validate and decode one operations-file line, without changing any data.
# input: a raw line of text
# output: (operation, state or field, threshold), or None for a blank line
def parse_operation(line: str) -> tuple[str, str, float] | None:
    if not line.strip():
        return None

    parts = [part.strip() for part in line.split(":")]
    name = parts[0]
    if name not in ARG_COUNTS:
        raise ValueError(f"unknown operation: {name}")
    if len(parts) - 1 != ARG_COUNTS[name]:
        raise ValueError(f"{name} expects {ARG_COUNTS[name]} argument(s)")

    if len(parts) == 1:
        return name, "", 0.0

    argument = parts[1]
    if name == "filter-state":
        if not argument:
            raise ValueError("missing state abbreviation")
        return name, argument, 0.0

    if argument not in FIELDS:
        raise ValueError(f"unsupported field: {argument}")

    threshold = 0.0
    if len(parts) == 3:
        try:
            threshold = float(parts[2])
        except ValueError:
            raise ValueError(f"invalid number: {parts[2]}") from None
        if not isfinite(threshold):
            raise ValueError(f"invalid number: {parts[2]}")
    return name, argument, threshold


# Run one validated command using helpers from Project 3.
# input: current counties and the parsed operation
# output: next county list and the lines to print
def execute_operation(
    counties: list[CountyDemographics], operation: tuple[str, str, float]
) -> tuple[list[CountyDemographics], list[str]]:
    name, argument, threshold = operation

    if name == "display":
        return counties, [
            (f"{county.county}, {county.state} | Age: {county.age} | "
             f"Education: {county.education} | Ethnicities: {county.ethnicities} | "
             f"Income: {county.income} | Population: {county.population}")
            for county in counties
        ]
    if name == "filter-state":
        selected = hw3.filter_by_state(counties, argument)
        return selected, [f"Filter: state == {argument} ({len(selected)} entries)"]
    if name == "population-total":
        return counties, [f"2014 population: {hw3.population_total(counties)}"]

    group, key = argument.split(".", 1)
    if name == "filter-gt" or name == "filter-lt":
        greater = name == "filter-gt"
        if group == "Education":
            filter_fn = hw3.education_greater_than if greater else hw3.education_less_than
            selected = filter_fn(counties, key, threshold)
        elif group == "Ethnicities":
            filter_fn = hw3.ethnicity_greater_than if greater else hw3.ethnicity_less_than
            selected = filter_fn(counties, key, threshold)
        else:
            poverty_filter = (hw3.below_poverty_level_greater_than if greater
                              else hw3.below_poverty_level_less_than)
            selected = poverty_filter(counties, threshold)
        comparison = "gt" if greater else "lt"
        return selected, [f"Filter: {argument} {comparison} {threshold} ({len(selected)} entries)"]

    if name == "population":
        if group == "Education":
            result = hw3.population_by_education(counties, key)
        elif group == "Ethnicities":
            result = hw3.population_by_ethnicity(counties, key)
        else:
            result = hw3.population_below_poverty_level(counties)
        return counties, [f"2014 {argument} population: {result}"]

    if hw3.population_total(counties) == 0:
        raise ValueError("percentage is undefined because total 2014 population is zero")
    if group == "Education":
        result = hw3.percent_by_education(counties, key)
    elif group == "Ethnicities":
        result = hw3.percent_by_ethnicity(counties, key)
    else:
        result = hw3.percent_below_poverty_level(counties)
    return counties, [f"2014 {argument} percentage: {result}"]


# Run an operations file using the path passed on the command line.
# input: no parameters; expects one path in sys.argv
# output: None; prints results and error messages
def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python hw4.py <operations-file> (exactly one file required)")
        return

    path = sys.argv[1]
    try:
        with open(path, encoding="utf-8-sig") as operations:
            current = build_data.get_data()
            print(f"Initial entries: {len(current)}")
            for line_number, line in enumerate(operations, start=1):
                try:
                    operation = parse_operation(line)
                    if operation is None:
                        continue
                    next_counties, messages = execute_operation(current, operation)
                except ValueError as error:
                    print(f"Error on line {line_number}: {error}")
                    continue
                current = next_counties
                for message in messages:
                    print(message)
    except (OSError, UnicodeDecodeError) as error:
        print(f"Error reading operations file {path}: {error}")


if __name__ == "__main__":
    main()

