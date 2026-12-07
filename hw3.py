"""Calculations and filters for the county demographics dataset."""

from data import CountyDemographics

POVERTY = "Persons Below Poverty Level"


# Add the 2014 populations of the counties.
# input: a list of counties
# output: the total number of residents
def population_total(counties: list[CountyDemographics]) -> int:
    total = 0
    for county in counties:
        total += int(county.population["2014 Population"])
    return total


# Select counties in a given state.
# input: counties and a state abbreviation
# output: a new list of matching counties
def filter_by_state(counties: list[CountyDemographics], state: str) -> list[CountyDemographics]:
    return [county for county in counties if county.state == state]


# Estimate the number of residents in a category.
# input: counties, a dictionary attribute name, and a percentage key
# output: estimated total residents in the category
def _population_for_field(counties: list[CountyDemographics], group: str, key: str) -> float:
    total = 0.0
    for county in counties:
        fields = getattr(county, group)
        percent = fields.get(key, 0.0)
        total += county.population["2014 Population"] * percent / 100
    return total


# Convert a category count into a percentage of all residents.
# input: counties and estimated residents in the category
# output: population-weighted percentage, or 0.0 if the population is zero
def _overall_percent(counties: list[CountyDemographics], amount: float) -> float:
    total = population_total(counties)
    if total == 0:
        return 0.0
    return 100 * amount / total


# Apply a strict comparison to one stored percentage.
# input: counties, dictionary attribute, key, threshold, and whether to use greater-than
# output: a new list of counties passing the comparison
def _filter_by_field(counties: list[CountyDemographics], group: str, key: str, threshold: float,
                     greater: bool) -> list[CountyDemographics]:
    selected = []
    for county in counties:
        fields = getattr(county, group)
        if key not in fields:
            continue
        value = fields[key]
        if greater and value > threshold:
            selected.append(county)
        elif not greater and value < threshold:
            selected.append(county)
    return selected


# Estimate the number of residents in the education category.
# input: counties and a percentage key
# output: estimated number of residents
def population_by_education(counties: list[CountyDemographics], key: str) -> float:
    return _population_for_field(counties, "education", key)


# Find the weighted education percentage.
# input: counties and a percentage key
# output: percentage of the selected population
def percent_by_education(counties: list[CountyDemographics], key: str) -> float:
    return _overall_percent(counties, population_by_education(counties, key))


# Keep counties strictly above the education threshold.
# input: counties and a percentage key and a percentage threshold
# output: a new list of matching counties
def education_greater_than(counties: list[CountyDemographics], key: str,
                        threshold: float) -> list[CountyDemographics]:
    return _filter_by_field(counties, "education", key, threshold, True)


# Keep counties strictly below the education threshold.
# input: counties and a percentage key and a percentage threshold
# output: a new list of matching counties
def education_less_than(counties: list[CountyDemographics], key: str,
                     threshold: float) -> list[CountyDemographics]:
    return _filter_by_field(counties, "education", key, threshold, False)


# Estimate the number of residents in the ethnicity category.
# input: counties and a percentage key
# output: estimated number of residents
def population_by_ethnicity(counties: list[CountyDemographics], key: str) -> float:
    return _population_for_field(counties, "ethnicities", key)


# Find the weighted ethnicity percentage.
# input: counties and a percentage key
# output: percentage of the selected population
def percent_by_ethnicity(counties: list[CountyDemographics], key: str) -> float:
    return _overall_percent(counties, population_by_ethnicity(counties, key))


# Keep counties strictly above the ethnicity threshold.
# input: counties and a percentage key and a percentage threshold
# output: a new list of matching counties
def ethnicity_greater_than(counties: list[CountyDemographics], key: str,
                        threshold: float) -> list[CountyDemographics]:
    return _filter_by_field(counties, "ethnicities", key, threshold, True)


# Keep counties strictly below the ethnicity threshold.
# input: counties and a percentage key and a percentage threshold
# output: a new list of matching counties
def ethnicity_less_than(counties: list[CountyDemographics], key: str,
                     threshold: float) -> list[CountyDemographics]:
    return _filter_by_field(counties, "ethnicities", key, threshold, False)


# Estimate the number of residents in the poverty category.
# input: counties
# output: estimated number of residents
def population_below_poverty_level(counties: list[CountyDemographics]) -> float:
    return _population_for_field(counties, "income", POVERTY)


# Find the weighted poverty percentage.
# input: counties
# output: percentage of the selected population
def percent_below_poverty_level(counties: list[CountyDemographics]) -> float:
    return _overall_percent(counties, population_below_poverty_level(counties))


# Keep counties strictly above the poverty threshold.
# input: counties and a percentage threshold
# output: a new list of matching counties
def below_poverty_level_greater_than(counties: list[CountyDemographics],
                                  threshold: float) -> list[CountyDemographics]:
    return _filter_by_field(counties, "income", POVERTY, threshold, True)


# Keep counties strictly below the poverty threshold.
# input: counties and a percentage threshold
# output: a new list of matching counties
def below_poverty_level_less_than(counties: list[CountyDemographics],
                               threshold: float) -> list[CountyDemographics]:
    return _filter_by_field(counties, "income", POVERTY, threshold, False)

