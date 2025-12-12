# Wikidata SPARQL Query Examples

This document provides comprehensive examples of SPARQL queries you can use with the Wikidata MCP server.

## Table of Contents

1. [Basic Queries](#basic-queries)
2. [People and Biography](#people-and-biography)
3. [Geography](#geography)
4. [Science and Awards](#science-and-awards)
5. [Culture and Arts](#culture-and-arts)
6. [Organizations](#organizations)
7. [Advanced Patterns](#advanced-patterns)

---

## Basic Queries

### Get Basic Information About an Entity

```sparql
SELECT ?property ?propertyLabel ?value ?valueLabel WHERE {
  wd:Q937 ?p ?value .  # Q937 = Albert Einstein
  ?property wikibase:directClaim ?p .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
LIMIT 100
```

### Count Instances by Type

```sparql
SELECT ?type ?typeLabel (COUNT(?item) AS ?count) WHERE {
  ?item wdt:P31 ?type .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
GROUP BY ?type ?typeLabel
ORDER BY DESC(?count)
LIMIT 20
```

---

## People and Biography

### Find People Born in a City

```sparql
SELECT DISTINCT ?person ?personLabel ?birthDate WHERE {
  ?person wdt:P31 wd:Q5 .          # instance of human
  ?person wdt:P19 wd:Q78 .         # place of birth: Basel
  OPTIONAL { ?person wdt:P569 ?birthDate . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY ?birthDate
LIMIT 100
```

### Find Living People Over 100 Years Old

```sparql
SELECT ?person ?personLabel ?birthDate (YEAR(NOW()) - YEAR(?birthDate) as ?age) WHERE {
  ?person wdt:P31 wd:Q5 .
  ?person wdt:P569 ?birthDate .
  FILTER NOT EXISTS { ?person wdt:P570 ?deathDate }
  FILTER (YEAR(NOW()) - YEAR(?birthDate) > 100)
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY ?birthDate
LIMIT 50
```

### Find Family Relations

```sparql
SELECT ?person ?personLabel ?child ?childLabel WHERE {
  wd:Q937 wdt:P40 ?child .  # Q937 (Einstein) has child
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
```

### Find People by Occupation

```sparql
SELECT ?person ?personLabel ?birthDate WHERE {
  ?person wdt:P31 wd:Q5 .          # human
  ?person wdt:P106 wd:Q901 .       # occupation: scientist
  ?person wdt:P569 ?birthDate .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY DESC(?birthDate)
LIMIT 50
```

---

## Geography

### List All Countries and Their Capitals

```sparql
SELECT ?country ?countryLabel ?capital ?capitalLabel ?population WHERE {
  ?country wdt:P31 wd:Q3624078 .   # sovereign state
  OPTIONAL { ?country wdt:P36 ?capital . }
  OPTIONAL { ?country wdt:P1082 ?population . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY DESC(?population)
```

### Find Cities by Population Range

```sparql
SELECT ?city ?cityLabel ?country ?countryLabel ?population WHERE {
  ?city wdt:P31 wd:Q515 .          # instance of city
  ?city wdt:P1082 ?population .
  ?city wdt:P17 ?country .
  FILTER (?population > 1000000 && ?population < 5000000)
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY DESC(?population)
LIMIT 50
```

### Find Geographic Coordinates

```sparql
SELECT ?place ?placeLabel ?coords WHERE {
  ?place wdt:P31 wd:Q515 .         # cities
  ?place wdt:P17 wd:Q39 .          # in Switzerland
  ?place wdt:P625 ?coords .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
LIMIT 100
```

### Find Mountain Peaks Above Certain Altitude

```sparql
SELECT ?mountain ?mountainLabel ?elevation ?coords WHERE {
  ?mountain wdt:P31 wd:Q8502 .     # mountain
  ?mountain wdt:P2044 ?elevation .
  OPTIONAL { ?mountain wdt:P625 ?coords . }
  FILTER (?elevation > 4000)
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY DESC(?elevation)
LIMIT 50
```

---

## Science and Awards

### Nobel Prize Winners

```sparql
SELECT ?person ?personLabel ?awardYear ?prizeLabel WHERE {
  ?person wdt:P166 ?prize .
  ?prize wdt:P31 wd:Q7191 .        # instance of Nobel Prize
  OPTIONAL {
    ?person p:P166 [ps:P166 ?prize; pq:P585 ?awardYear] .
  }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY DESC(?awardYear)
LIMIT 100
```

### Find Scientists Who Discovered Elements

```sparql
SELECT ?element ?elementLabel ?discoverer ?discovererLabel ?year WHERE {
  ?element wdt:P31 wd:Q11344 .     # chemical element
  ?element wdt:P61 ?discoverer .   # discoverer
  OPTIONAL { ?element wdt:P575 ?year . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY ?element
```

### Universities and Their Notable Alumni

```sparql
SELECT ?university ?universityLabel ?person ?personLabel WHERE {
  ?person wdt:P69 ?university .    # educated at
  ?person wdt:P166 wd:Q7191 .      # received Nobel Prize
  ?university wdt:P31 wd:Q3918 .   # instance of university
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
LIMIT 100
```

### Patents by Inventor

```sparql
SELECT ?patent ?patentLabel ?inventor ?inventorLabel ?filingDate WHERE {
  ?patent wdt:P31 wd:Q253623 .     # instance of patent
  ?patent wdt:P61 ?inventor .
  OPTIONAL { ?patent wdt:P577 ?filingDate . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY DESC(?filingDate)
LIMIT 50
```

---

## Culture and Arts

### Books by Author

```sparql
SELECT ?book ?bookLabel ?publicationDate WHERE {
  ?book wdt:P50 wd:Q5682 .         # author: Miguel de Cervantes
  ?book wdt:P31 wd:Q7725634 .      # instance of literary work
  OPTIONAL { ?book wdt:P577 ?publicationDate . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY ?publicationDate
```

### Movies by Director

```sparql
SELECT ?movie ?movieLabel ?releaseDate WHERE {
  ?movie wdt:P31 wd:Q11424 .       # instance of film
  ?movie wdt:P57 wd:Q56094 .       # director: Steven Spielberg
  OPTIONAL { ?movie wdt:P577 ?releaseDate . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY DESC(?releaseDate)
LIMIT 50
```

### Paintings by Artist

```sparql
SELECT ?painting ?paintingLabel ?date ?location ?locationLabel WHERE {
  ?painting wdt:P31 wd:Q3305213 .  # instance of painting
  ?painting wdt:P170 wd:Q5582 .    # creator: Vincent van Gogh
  OPTIONAL { ?painting wdt:P571 ?date . }
  OPTIONAL { ?painting wdt:P276 ?location . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY ?date
```

### Music Albums by Artist

```sparql
SELECT ?album ?albumLabel ?releaseDate WHERE {
  ?album wdt:P31 wd:Q482994 .      # instance of album
  ?album wdt:P175 wd:Q1299 .       # performer: The Beatles
  OPTIONAL { ?album wdt:P577 ?releaseDate . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY ?releaseDate
```

---

## Organizations

### Companies Founded in a Year

```sparql
SELECT ?company ?companyLabel ?foundingDate ?founder ?founderLabel WHERE {
  ?company wdt:P31 wd:Q4830453 .   # business enterprise
  ?company wdt:P571 ?foundingDate .
  OPTIONAL { ?company wdt:P112 ?founder . }
  FILTER (YEAR(?foundingDate) = 2000)
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY ?foundingDate
```

### Universities Ranked by Student Count

```sparql
SELECT ?university ?universityLabel ?country ?countryLabel ?students WHERE {
  ?university wdt:P31 wd:Q3918 .   # instance of university
  ?university wdt:P2196 ?students . # student count
  ?university wdt:P17 ?country .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY DESC(?students)
LIMIT 50
```

### International Organizations and Their Members

```sparql
SELECT ?org ?orgLabel ?member ?memberLabel WHERE {
  ?org wdt:P31 wd:Q484652 .        # international organization
  ?org wdt:P463 ?member .          # member
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
LIMIT 100
```

---

## Advanced Patterns

### Using OPTIONAL and FILTER

```sparql
SELECT ?person ?personLabel ?birthDate ?deathDate WHERE {
  ?person wdt:P31 wd:Q5 .
  ?person wdt:P106 wd:Q901 .       # scientist
  OPTIONAL { ?person wdt:P569 ?birthDate . }
  OPTIONAL { ?person wdt:P570 ?deathDate . }
  FILTER (?birthDate > "1900-01-01"^^xsd:dateTime)
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY ?birthDate
LIMIT 100
```

### Using Property Paths (Transitive Queries)

```sparql
# Find all subclasses of vehicle
SELECT ?subclass ?subclassLabel WHERE {
  ?subclass wdt:P279* wd:Q42889 .  # subclass of vehicle (transitive)
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
LIMIT 100
```

### Using UNION

```sparql
SELECT ?person ?personLabel ?award ?awardLabel WHERE {
  ?person wdt:P31 wd:Q5 .
  {
    ?person wdt:P166 wd:Q7191 .    # Nobel Prize
    BIND(wd:Q7191 AS ?award)
  } UNION {
    ?person wdt:P166 wd:Q37922 .   # Fields Medal
    BIND(wd:Q37922 AS ?award)
  }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
LIMIT 100
```

### Aggregation with GROUP BY

```sparql
SELECT ?country ?countryLabel (COUNT(?city) as ?cityCount) WHERE {
  ?city wdt:P31 wd:Q515 .          # cities
  ?city wdt:P17 ?country .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
GROUP BY ?country ?countryLabel
ORDER BY DESC(?cityCount)
LIMIT 20
```

### Using BIND for Calculations

```sparql
SELECT ?person ?personLabel ?birthDate ?age WHERE {
  ?person wdt:P31 wd:Q5 .
  ?person wdt:P569 ?birthDate .
  FILTER NOT EXISTS { ?person wdt:P570 ?deathDate }
  BIND(YEAR(NOW()) - YEAR(?birthDate) AS ?age)
  FILTER (?age > 90)
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . }
}
ORDER BY DESC(?age)
LIMIT 50
```

---

## Tips for Writing Efficient Queries

1. **Always use LIMIT**: Prevents overwhelming results
2. **Use OPTIONAL carefully**: Can slow down queries
3. **Filter early**: Place FILTER clauses close to the relevant patterns
4. **Use specific types**: Start with `?item wdt:P31 wd:QXX` to limit scope
5. **Add language labels**: Use `SERVICE wikibase:label` for readable results
6. **Check property existence**: Use `FILTER EXISTS` or `FILTER NOT EXISTS`
7. **Optimize with DISTINCT**: Remove duplicates when needed

---

## Common Property IDs Reference

| ID | Property | Example |
|----|----------|---------|
| P31 | instance of | wd:Q5 (human) |
| P279 | subclass of | |
| P17 | country | |
| P19 | place of birth | |
| P20 | place of death | |
| P27 | country of citizenship | |
| P36 | capital | |
| P50 | author | |
| P57 | director | |
| P61 | discoverer/inventor | |
| P69 | educated at | |
| P106 | occupation | |
| P112 | founder | |
| P166 | award received | |
| P170 | creator | |
| P175 | performer | |
| P276 | location | |
| P463 | member of | |
| P569 | date of birth | |
| P570 | date of death | |
| P571 | inception | |
| P577 | publication date | |
| P625 | coordinate location | |
| P1082 | population | |
| P2044 | elevation above sea level | |
| P2196 | students count | |

## Common Entity IDs Reference

| ID | Entity |
|----|--------|
| Q5 | human |
| Q515 | city |
| Q6256 | country |
| Q3624078 | sovereign state |
| Q3918 | university |
| Q7191 | Nobel Prize |
| Q11424 | film |
| Q7725634 | literary work |
| Q3305213 | painting |
| Q482994 | album |
| Q901 | scientist |
| Q8502 | mountain |
| Q11344 | chemical element |

---

For more examples, visit the [Wikidata SPARQL Examples](https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service/queries/examples) page.
