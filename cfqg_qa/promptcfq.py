generate_misconception_prompt = """I will give you a question, the correct answer, and a student's incorrect answer. Please analyze the student's misconception based on their incorrect answer and the question.
Here is a example for your reference.
example1:
input:
{ 
    "Question": "what is the area that are part of Central America and the currency used in the country is United States Dollar",
    "Correct_answer": "Panama",
    "Student_answer": "United States Virgin Islands"
}

output:
The question asks for a country that is located in Central America and uses the United States Dollar. However, the student answered "United States Virgin Islands," which indicates that the student believes the United States Virgin Islands is located in Central America and uses the United States Dollar.
{ 
    "Student's misconception":"United States Virgin Islands is located in Central America and uses the United States Dollar."
}
Here is the task，you should keep the json format: 
# Do not use your own knowledge to answer.
input: 
"""

generate_sparql_prompt = """I will give you a set of relations, some entity IDs and a [question] you need to query. I am currently using the Freebase dataset. Please generate a SPARQL query to find evidence which can help to answer the [question].You can use information below to construct a SPARQL query to retrieve the facts you need.Also describe in natural language the fact that this query statement is retrieving, and use [query_entity] to represent the query result.Please output according to the format of the example.

requierments:
Remember to use ns: as a prefix for http://rdf.freebase.com/ns/. 

Please make sure that your SPARQL query retrieves the ID. Please try to include more semantically similar relations and avoid omissions.

Here is an example:
[question]:Which country import from Brazil?.
The following is a set of relations you can use:
defaultdict(<class 'set'>, {'country': {'location.country.languages_spoken', 'language.human_language.main_country', 'location.statistical_region.places_imported_from', 'location.country.administrative_divisions', 'location.imports_and_exports.imported_from', 'language.human_language.countries_spoken_in', 'location.statistical_region.places_exported_to', 'location.country.official_language'}, 'language': {'location.country.languages_spoken', 'language.human_language.region', 'language.human_language.countries_spoken_in', 'language.human_language.main_country', 'location.country.official_language'}})
Some entity IDs you can use in the query:
"m.06s_2": "Sierra Leone",
"m.05zjd": "Portuguese Language",
"m.015fr": "Brazil"

output:
{
    "Sparql1":{
        "Description":"...",
        "Facts-text":"[query_entity] imports from Brazil",
        "Sparql_sentence":"PREFIX ns: <http://rdf.freebase.com/ns/>\\n\\n..."
    }，
    "Sparql2":{
        ...
    }
}
Here is the task, you should keep the same json format:
# Do not use markdown format.
# Please query by entity ID instead of name.
input:
"""

generate_sparql_prompt2 = """I will give you a set of relations, some entity IDs and a [question] you need to query. I am currently using the Freebase dataset. Please generate a SPARQL query to find evidence which can help to answer the [question].You can use information below to construct a SPARQL query to retrieve the facts you need.Also describe in natural language the fact that this query statement is retrieving, and use [query_entity] to represent the query result.

requierments:
Remember to use ns: as a prefix for http://rdf.freebase.com/ns/. 

Please make sure that your SPARQL query retrieves the ID. Please try to include more semantically similar relations and avoid omissions.

Here is an example:
[question]:Which country import from Brazil?.
The following is a set of relations you can use:
defaultdict(<class 'set'>, {'country': {'location.country.languages_spoken', 'language.human_language.main_country', 'location.statistical_region.places_imported_from', 'location.country.administrative_divisions', 'location.imports_and_exports.imported_from', 'language.human_language.countries_spoken_in', 'location.statistical_region.places_exported_to', 'location.country.official_language'}, 'language': {'location.country.languages_spoken', 'language.human_language.region', 'language.human_language.countries_spoken_in', 'language.human_language.main_country', 'location.country.official_language'}})
Some entity IDs you can use in the query:
"m.06s_2": "Sierra Leone",
"m.05zjd": "Portuguese Language",
"m.015fr": "Brazil"

output:
{
    "Sparql1":{
        "Description":"This approach assumes we can directly use the 'location.imports_and_exports.imported_from' field to represent which countries import from Brazil.",
        "Facts-text":"[query_entity] imports from Brazil.",
        "Sparql_sentence":"PREFIX ns: <http://rdf.freebase.com/ns/>\\n\\nSELECT ?entity\\nWHERE {\\n?entity ns:location.imports_and_exports.imported_from ns:m.015fr.\\n}"
    }，
    "Sparql2":{
        "Description":"Another possible modeling structure is to use the 'places_exported_to' field to find countries Brazil exports to(i.e., countries that import from Brazil)."
        "Facts-text":"Brazil export to [query_entity].",
        "Sparql_sentence":"PREFIX ns: <http://rdf.freebase.com/ns/>\\n\\nSELECT ?entity\\nWHERE {\\nns:m.015fr ns:location.statistical_region.places_exported_to ?entity .\\n}"
    }，
    "Sparql3":{
        "Description":"'location.statistical_region.places_imported_from' may be better than the 'location.imports_and_exports.imported_from' field to represent which countries import from Brazil.",
        "Facts-text":"[query_entity] imports from Brazil.",
        "Sparql_sentence":"PREFIX ns: <http://rdf.freebase.com/ns/>\\n\\nSELECT ?entity\\nWHERE {\\n?entity ns:location.statistical_region.places_imported_from ns:m.015fr.\\n}"
    }，
    "Sparql4":{
        "Description":"In Freebase, such relationships are often represented using intermediate entities that do not have explicit semantic meaning themselves. We can use the location.statistical_region.places_imported_from to connect to an intermediate node.",
        "Facts-text":"[query_entity] imports from a intermediate_node, and intermediate_node imports from Brazil.",
        "Sparql_sentence":"PREFIX ns: <http://rdf.freebase.com/ns/>\\n\\nSELECT ?entity\\nWHERE {\\n?entity ns:location.statistical_region.places_imported_from ?   importEntity.\\n?importEntity ns:location.imports_and_exports.imported_from ns:m.015fr.\\n}"
    },
    "Sparql5":{
        ...
    }
}
Here is the task, you should keep the same json format:
# Do not use markdown format.
# Please query by entity ID instead of name.
input:
"""



top5_prompt = """You will be given a question, its correct answer, the student's answer, and a entity list. Please choose the top-3 most relevant entity.
There is an example for you to study. Please give the answer following the instruction of example strictly, and doesn't need any addition information.

#Here is the example:
example input:
Question: what is the area that are part of Central America and the currency used in the country is United States Dollar,
Correct_answer: Panama.
Student_answer: United Sates Virgin Islands.
Triplet:('United States Dollar', 'finance.currency.countries_used', ['Palau', 'Guam', 'Northern Mariana Islands', 'United States Virgin Islands', 'Netherlands', 'United States of America', 'Kingdom of the Netherlands', 'Federated States of Micronesia', 'Bonaire', 'Caribbean special municipalities of the Netherlands', 'Ecuador', 'Zimbabwe', 'American Samoa', 'Marshall Islands', 'Turks and Caicos Islands', 'El Salvador', 'Puerto Rico', 'Timor-Leste', 'Panama', 'British Virgin Islands'])
Entity_list: ['Palau', 'Guam', 'Northern Mariana Islands', 'United States Virgin Islands', 'Netherlands', 'United States of America', 'Kingdom of the Netherlands', 'Federated States of Micronesia', 'Bonaire', 'Caribbean special municipalities of the Netherlands', 'Ecuador', 'Zimbabwe', 'American Samoa', 'Marshall Islands', 'Turks and Caicos Islands', 'El Salvador', 'Puerto Rico', 'Timor-Leste', 'Panama', 'British Virgin Islands']
example output:
["Panama", "United Sates Virgin Islands", "El Salvador"]
Here is the task，make sure the entity you chose is the top-3 most relevant to the Question and answers:
"""


search_related_prompt = """You will be given a question and the Topic entity. 
I collect the triplets from knowledge graph that are formatted as ([Topic entity], Relation, [Entity]), or its reverse ([Entity], Reverse_Relation, [Topic entity]).
Please rate the triplets that are most has relation A with the Question and answers and given the top-4 most relevant triplets.
There is an example for you to study. Please give the answer following the instruction of example strictly, and doesn't need any addition information.

#Here is the example:
Question: what is the area that are part of Central America and the currency used in the country is United States Dollar,
[Topic entity]: ['United States Virgin Islands'],
Triplet: [Topic entity], Relation, [Entity]
Relations: ['location.location.containedby', 'location.location.contains', 'location.location.events', 'location.location.geolocation', 'location.location.people_born_here', 'location.location.time_zones', 'location.statistical_region.population', 'sports.sports_team_location.teams', 'topic_server.population_number', 'base.aareas.schema.administrative_area.administrative_parent', 'base.biblioness.bibs_location.country', 'base.biblioness.bibs_location.loc_type', 'government.governmental_jurisdiction.governing_officials', 'government.governmental_jurisdiction.government_bodies', 'location.administrative_division.country', 'location.administrative_division.fips_10_4_region_code', 'location.administrative_division.first_level_division_of', 'location.administrative_division.iso_3166_2_code', 'user.avh.default_domain.ellerdale_topic.ellerdale_id', 'base.ontologies.ontology_instance.equivalent_instances', 'location.country.capital', 'location.country.currency_used', 'location.country.national_anthem', 'base.aareas.schema.administrative_area.adjectival_form', 'base.aareas.schema.administrative_area.pertinent_type']
Triplet: [Entity], Reverse_Relation, [contradiction Entity]
Reverse_Relations: ['location.postal_code.country', 'organization.organization.geographic_scope', 'base.mapcentral.fgdc_identification.place_keyword_s', 'film.film.country', 'language.human_language.main_country', 'location.location.containedby', 'location.location.contains', 'music.release.region', 'people.deceased_person.place_of_death', 'people.person.nationality', 'people.person.place_of_birth', 'people.place_lived.location', 'sports.sports_team.location', 'time.event.locations', 'time.time_zone.locations_in_this_time_zone', 'base.aareas.schema.administrative_area.administrative_children', 'base.biblioness.bibs_location.country', 'broadcast.broadcast.area_served', 'film.film_festival.location', 'base.conservationaction.documented_priority_species.location', 'base.usnationalparks.us_national_park.state', 'location.adjoining_relationship.adjoins', 'base.ontologies.ontology_instance_mapping.freebase_topic', 'base.wordnet.synset.equivalent_topic', 'finance.currency.countries_used', 'location.country.administrative_divisions', 'location.country.first_level_divisions']
Answer:
{
    "Relation1": {
        "form":"tail",
        "relation": "location.location.containedby",
        "fact-text":"United States Virgin Islands is part of [Entity]",
        "description": "This triplet indicates which team emerged as the champion of the 2014 World Series, providing crucial evidence for validating the correct answer."
    },
    "Relation2": {
        "form": "head",
        "relation": "finance.currency.countries_used",
        "fact-text": "[Entity] is used in United States Virgin Islands",
        "description": "This triplet confirms that the currency condition of the question is met by [Entity]."
    },
    "Relation3": {
        "form": "tail",
        "relation": "location.administrative_division.first_level_division_of",
        "fact-text": "United States Virgin Islands is a first-level division of [Entity]",
        "description": "Helps validate whether the USVI is a sovereign country or merely a territory, relevant to the question about 'countries'."
    },
    "Relation4": {
        ...
    }
}
PS: If there are triples with very similar content, select only one at random. Such as (United States Virgin Islands, location.location.containedby, [Entity]) and ([Entity], location.location.contains, United States Virgin Islands).
Here is the task, make sure your format is json:
"""

guess2info_prompt2 = """I will give you a question, the correct answer, the student's response, and a hypothesis about the student's understanding.
Assume that you currently know nothing about any of this and cannot rely on your prior knowledge.
Please analyze what information you would need to obtain in order to verify the hypothesis.
I am currently using the Freebase dataset. 
And then please generate a SPARQL query to find evidence for the [info].You can use this information to construct a SPARQL query to retrieve the facts you need.
Remember to use ns: as a prefix for http://rdf.freebase.com/ns/.
The following is a dictionary of usable relations:
input:
{ 
    "Question": "what is the area that are part of Central America and the currency used in the country is United States Dollar",
    "Correct_answer": "Panama",
    "Student_answer": "United States Virgin Islands",
    "Topic_entity":"Central America",
    "Guess":"The student incorrectly identified the geographical affiliation of the U.S. Virgin Islands."  
}
The following is a set of relations you can use:
defaultdict(<class 'set'>, {'currency': {'finance.currency.sub_units', 'finance.currency.currency_code', 'finance.currency.countries_formerly_used', 'base.coinsdaily.coin_type.issuer', 'finance.currency.countries_used'}, 'country': {'finance.currency.countries_used', 'location.location.contains', 'location.administrative_division.first_level_division_of', 'location.country.capital', 'location.location.containedby', 'location.country.currency_used'}, 'region': {'location.location.containedby', 'user.tsegaran.random.taxonomy_subject.entry', 'meteorology.cyclone_affected_area.cyclones', 'location.location.contains'}})
defaultdict(<class 'set'>, {'currency': set(), 'country': {('location.location.containedby', 'location.location.contains'), ('location.country.currency_used', 'finance.currency.countries_used'), ('location.location.containedby', 'base.locations.continents.countries_within')}, 'region': set()})
Some entity IDs you can use in the query:
"m.01tzh": "Central America",
"m.09nqf": "United States Dollar", 
"m.07ww5": "United States Virgin Islands"

output:
To verify whether the student "incorrectly identified the geographical affiliation of the U.S. Virgin Islands," we need the following:
The official or educational definition of the countries or regions included in Central America.
The actual geographical and political affiliation of the U.S. Virgin Islands.

Only with this information can we determine whether the student mistakenly categorized a region that does not belong to Central America as part of it, and thereby verify the accuracy of the "guess."
Then we need to generate SPARQL query statements.
Among the available properties you provided, location.location.containedby is the key attribute, indicating that a specific geographic location is contained within another location.
SPARQL Query: Parent geographical affiliation of the U.S. Virgin Islands
<sparql-s>
PREFIX ns: <http://rdf.freebase.com/ns/>

SELECT DISTINCT ?region ?region_name
WHERE {
    ns:m.05ww5 ns:location.location.containedby ?region .
    ?region ns:type.object.name ?region_name .
    FILTER (lang(?region_name) = "en")
}
<sparql-e>
The property location.location.contains is used to retrieve the places (such as countries or regions) that a certain area includes.
By pairing it with the entity ID ns:m.01tzh (representing Central America), we can obtain the countries or regions it officially includes.

SPARQL Query: Countries or regions included in Central America
<sparql-s>
PREFIX ns: <http://rdf.freebase.com/ns/>

SELECT DISTINCT ?country ?country_name
WHERE {
  ns:m.01tzh ns:location.location.contains ?country .
  ?country ns:type.object.name ?country_name .
  FILTER (lang(?country_name) = "en")
}
<sparql-e>
"""


search_prune_prompt = """You will be given a Question that contains a key topic entity.
I collect the triplets from knowledge graph that are formatted as ([Topic Entity], Relation, [Entity]), or its reverse ([Entity], Reverse_Relation, [Topic Entity]).
Please rate the triplets that contributes to the Question and [Topic Entity] and given the top-5 most relevant triplets.
And then please analysis whether each triplet is directly related to solve the question step by step.
If yes, please describe the triplet using natural language which must contains [Topic Entity] and [Entity].
There is an example for you to study. Please give the answer following the instruction of example strictly, and doesn't need any addition information.

#Here is the example:
Question: Who played the Character Dorothy in a film?
Topic Entity: Character Dorothy
Triplet: [Topic Entity], Relation, [Entity]
Relations: common.topic.article; fictional_universe.fictional_character.character_created_by; film.film_character.portrayed_in_films; book.book_character.appears_in_book
Triplet: [Entity], Reverse_Relation, [Topic Entity]
Reverse_Relations: film.performance.character; theater.theater_role.role; book.book.characters; tv.regular_tv_appearance.character; theater.play.characters; media_common.quotation.spoken_by_character
Answer: 
Triplet 1: [Entity], film.performance.character, Character Dorothy
This triplet connects the performances (and thus the actors) to the character Dorothy. This makes it straightforward to identify who played Dorothy in various performances. We have known the facts that The actor [Entity] played the character Dorothy based on this triple. The result is formatted as JSON format,
{
"facts-text": "The actor [Entity] played the character Dorothy.",
"relation": "film.performance.character",
"from": "Reverse_Relation",
"direct_related": "True",
"entity": "[Entity]"
}
Triple 2: Character Dorothy, film.film_character.portrayed_in_films, [Entity]
This triple  connects the character Dorothy to the films in which she has been portrayed. From these films, one can easily find the actors who played her. We have known the facts that the character Dorothy was played by the actor [Entity] based on this triple. The result is formatted as JSON format,
{
"facts-text": "The character Dorothy was played by the actor [Entity].",
"relation": "film.film_character.portrayed_in_films",
"from": "Relation",
"direct_related": "True",
"entity": "[Entity]"
}
Triple 3: Character Dorothy,  fictional_universe.fictional_character.character_created_by, [Entity]
This triple is less directly related to the specific question of who played Dorothy in a film. The result is formatted as JSON format,
{
"relation": "fictional_universe.fictional_character.character_created_by",
"from": "Relation",
"direct_related": "False"
}
Triple 4: ...
Triple 5: ...
Here is the task:
"""
