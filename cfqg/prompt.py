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


guess_iter_prompt = """You are a teacher. I will provide the following content:
A Question
The Student_answer
The Key_facts need to obtain
A list of Triple facts

#You should reason only based on the facts I provide, and not use any of your own knowledge.
This is a student's process of reflecting on their mistake. The triple facts represent the information gathered to help the student correct their error. Please analyze whether the current facts are sufficient to accomplish the following two tasks: first, to help the student recognize the mistake in their answer; and second, to identify the correct answer. If the facts are insufficient and these two tasks cannot be accomplished, please infer what additional facts the student may still be missing (i.e., information not included in the triple facts), and select one of these facts to write in the "Guess" field, along with the related "Topic_entity" in the corresponding field.

Here are two examples for your reference. Please strictly follow the format in the examples, and do not add any extra information or explanations.
example1:
input:
{ 
    "Question": "what is the area that are part of Central America and the currency used in the country is United States Dollar",
    "Student_answer": "United States Virgin Islands"
}
Triple facts:

output:
There are currently no facts in the Triple facts. I am still missing facts to demonstrate that the student's answer is incorrect, as well as facts to support the correct answer. At present, I need to know which countries are included in Central America and which of them use the United States Dollar in order to determine the correct answer. I choose the fact of which countries are included in Central America to generate my guess.
{ 
    "Guess":"The student may not know which countries are included in Central America.",
    "Topic_entity":['Central America']
}

example2:
input:
{ 
    "Question": "what is the area that are part of Central America and the currency used in the country is United States Dollar",
    "Student_answer": "United States Virgin Islands"
}
Triple facts:
For Guess 'The student may not know  which countries are included in Central America.' prepare some facts about 'The official or educational definition of the countries or regions included in Central America.':
(Central America, location.location.contains, [query_entity]),[query_entity] is ['Costa Rica', 'Guatemala', 'Gran Colombia', 'Honduras', 'El Salvador', 'Belize', 'Panama', 'La Amistad International Park', 'Condominios Panorama Life Torre I']
([query_entity], location.location.containedby, Central America),[query_entity] is ['Costa Rica', 'Guatemala', 'Gran Colombia', 'Honduras', 'El Salvador', 'Belize', 'Panama', 'La Amistad International Park', 'Condominios Panorama Life Torre I']

output:
The triple facts indicate that the United States Virgin Islands is not included in the set of countries that are part of Central America, which means the United States Virgin Islands is not part of Central America. I can use the fact that the United States Virgin Islands is not part of Central America to demonstrate that the student's answer is incorrect. However, I still lack the facts needed to support the correct answer. At present, I have the set of countries in Central America, and I still need to find out which of them use the United States Dollar. I choose the fact of which countries are included in Central America and uses the United States Dollar to generate my guess.
{ 
    "Guess":"The student may not know which countries are included in Central America and uses the United States Dollar.",
    "Topic_entity":["United States Dollar","Central America"]
}

If you believe student already known all the information, then output:
I already have sufficient facts and no longer need to make a guess.
{ 
    "Guess":"",
    "Topic_entity":[]
}

Here is the task，you should keep the json format: 
#You should reason only based on the facts I provide, and not use any of your own knowledge.For example: If I say "Tokyo has hosted the Olympic Games", you must not infer that "Japan has hosted the Olympic Games", because I didn't tell you that Tokyo is in Japan.
#The output must strictly follow JSON format.
#Do not use markdown format.
#You must extract the Topic_entity from the information I provide, and you should not alter its characters.
input:
"""

guess2evidence_prompt = """I will give you a question, the student's response, and a hypothesis about the student's understanding.
Assume that you currently know nothing about any of this and cannot rely on your prior knowledge.
Please analyze what information you would need most to obtain in order to verify the hypothesis.
here is an example:
input:
{ 
    "Question": "what is the area that are part of Central America and the currency used in the country is United States Dollar",
    "Student_answer": "United States Virgin Islands",
    "Guess":"The student may not know which countries are included in Central America.",
    "Topic_entity":["Central America"]
}
output:
To verify whether the student know which countries are included in Central America., we need:
The official or educational definition of the countries or regions included in Central America.
Only with this information can we determine whether the student know which countries are included in Central America, and thereby assess the accuracy of the guess.
{
    "info":"The official or educational definition of the countries or regions included in Central America."
}

Here is the task，you should keep the same json format: 
#Do not use markdown format.
input:
"""
evidence2query_prompt = """I will give you a set of relations, some entity IDs and a [Info] that you need to find related information. I am currently using the Freebase dataset. Please generate a SPARQL query to find evidence for the [info].You can use information below to construct a SPARQL query to retrieve the facts you need.Also Record all the triples involved in your query statement, and represent the query results with '[query_entity]'.

requierments:
Remember to use ns: as a prefix for http://rdf.freebase.com/ns/. 

Please make sure that your SPARQL query retrieves the ID. Please try to include more semantically similar relations and avoid omissions.

Here is an example:
[Info]:Country import from Brazil.
The following is a set of relations you can use:
defaultdict(<class 'set'>, {'country': {'location.statistical_region.places_imported_from', 'location.imports_and_exports.imported_from', 'location.statistical_region.places_exported_to'}, 'language': {'location.country.official_language'}})
Some entity IDs you can use in the query:
"m.06s_2": "Sierra Leone",
"m.05zjd": "Portuguese Language",
"m.015fr": "Brazil"

output:
{
    "Sparql1":{
        "Description":"This approach assumes we can directly use the 'location.imports_and_exports.imported_from' field to represent which countries import from Brazil.",
        "Triples":"([query_entity],location.imports_and_exports.imported_from,Brazil)",
        "Sparql_sentence":"PREFIX ns: <http://rdf.freebase.com/ns/>\\n\\nSELECT ?entity\\nWHERE {\\n?entity ns:location.imports_and_exports.imported_from ns:m.015fr.\\n}"
    }，
    "Sparql2":{
        "Description":"Another possible modeling structure is to use the 'places_exported_to' field to find countries Brazil exports to(i.e., countries that import from Brazil)."
        "Triples":"(Brazil,location.statistical_region.places_exported_to,[query_entity])",
        "Sparql_sentence":"PREFIX ns: <http://rdf.freebase.com/ns/>\\n\\nSELECT ?entity\\nWHERE {\\nns:m.015fr ns:location.statistical_region.places_exported_to ?entity .\\n}"
    }，
    "Sparql3":{
        "Description":"'location.statistical_region.places_imported_from' may be better than the 'location.imports_and_exports.imported_from' field to represent which countries import from Brazil.",
        "Triples":"([query_entity],location.statistical_region.places_imported_from,Brazil)",
        "Sparql_sentence":"PREFIX ns: <http://rdf.freebase.com/ns/>\\n\\nSELECT ?entity\\nWHERE {\\n?entity ns:location.statistical_region.places_imported_from ns:m.015fr.\\n}"
    }，
    "Sparql4":{
        ...
    }
}
Here is the task, you should keep the same json format:
#In triples represent the query results with '[query_entity]' like ([query_entity],location.imports_and_exports.imported_from,Brazil). 
#Do not use markdown format.
input:
"""

evidence2querynd_prompt = """I will give you a set of relations, some entity IDs and a [Info] that you need to find related information. I am currently using the Freebase dataset. Please generate a SPARQL query to find evidence for the [info].You can use information below to construct a SPARQL query to retrieve the facts you need.Also Record all the triples involved in your query statement, and represent the query results with '[query_entity]'.

requierments:
Remember to use ns: as a prefix for http://rdf.freebase.com/ns/. 

Please make sure that your SPARQL query retrieves the ID. Please try to include more semantically similar relations and avoid omissions.

Here is an example:
[Info]:Country import from Brazil.
The following is a set of relations you can use:
defaultdict(<class 'set'>, {'country': {'location.statistical_region.places_imported_from', 'location.imports_and_exports.imported_from', 'location.statistical_region.places_exported_to'}, 'language': {'location.country.official_language'}})
Here is the connectivity index for each relationship—the higher the number, the more entities the relationship connects. Please refer to this index as needed to assist you in selecting relationships based on your query:
defaultdict(<class 'set'>, {'location.country.languages_spoken':8, 'location.imports_and_exports.imported_from': 5, 'location.statistical_region.places_exported_to': 7,'location.country.official_language',5})
Some entity IDs you can use in the query:
"m.06s_2": "Sierra Leone",
"m.05zjd": "Portuguese Language",
"m.015fr": "Brazil"

output:
{
    "Sparql1":{
        "Description":"This approach assumes we can directly use the 'location.imports_and_exports.imported_from' field to represent which countries import from Brazil.",
        "Triples":"([query_entity],location.imports_and_exports.imported_from,Brazil)",
        "Sparql_sentence":"PREFIX ns: <http://rdf.freebase.com/ns/>\\n\\nSELECT ?entity\\nWHERE {\\n?entity ns:location.imports_and_exports.imported_from ns:m.015fr.\\n}"
    }，
    "Sparql2":{
        "Description":"Another possible modeling structure is to use the 'places_exported_to' field to find countries Brazil exports to(i.e., countries that import from Brazil)."
        "Triples":"(Brazil,location.statistical_region.places_exported_to,[query_entity])",
        "Sparql_sentence":"PREFIX ns: <http://rdf.freebase.com/ns/>\\n\\nSELECT ?entity\\nWHERE {\\nns:m.015fr ns:location.statistical_region.places_exported_to ?entity .\\n}"
    }，
    "Sparql3":{
        "Description":"'location.statistical_region.places_imported_from' may be better than the 'location.imports_and_exports.imported_from' field to represent which countries import from Brazil.",
        "Triples":"([query_entity],location.statistical_region.places_imported_from,Brazil)",
        "Sparql_sentence":"PREFIX ns: <http://rdf.freebase.com/ns/>\\n\\nSELECT ?entity\\nWHERE {\\n?entity ns:location.statistical_region.places_imported_from ns:m.015fr.\\n}"
    }，
    "Sparql4":{
        "Description":"In Freebase, such relationships are often represented using intermediate entities. We can use the location.statistical_region.places_imported_from field to connect to an intermediate node.",
        "Triples":"([query_entity],location.statistical_region.places_imported_from,[middle_entity]),([middle_entity],location.imports_and_exports.imported_from,Brazil) ",
        "Sparql_sentence":"PREFIX ns: <http://rdf.freebase.com/ns/>\n\nSELECT ?entity\nWHERE {\n?entity ns:location.statistical_region.places_imported_from ?   importEntity.\n?importEntity ns:location.imports_and_exports.imported_from ns:m.015fr.\n}"
    },
    "Sparql5":{
        ...
    }
}
Here is the task, you should keep the same json format:
#In triples represent the query results with '[query_entity]' like ([query_entity],location.imports_and_exports.imported_from,Brazil). 
#Do not use markdown format.
input:
"""

    # "Sparql4":{
    #     "Description":"In Freebase, such relationships are often represented using intermediate entities. We can use the location.statistical_region.places_imported_from field to connect to an intermediate node.",
    #     "Triples":"([query_entity],location.statistical_region.places_imported_from,[middle_entity]),([middle_entity],location.imports_and_exports.imported_from,Brazil) ",
    #     "Sparql_sentence":"PREFIX ns: <http://rdf.freebase.com/ns/>\n\nSELECT ?entity\nWHERE {\n?entity ns:location.statistical_region.places_imported_from ?   importEntity.\n?importEntity ns:location.imports_and_exports.imported_from ns:m.015fr.\n}"
    # }
guess2contradictions_prompt = """You will be given a question, the student's answer and some triple facts selected from knowlegde graph. You are a teacher. Now you need to compare the student's answer with the correct answer. According to the information and topic entity I provided, analyze one of the student's understanding of the topic entity, and identify the corresponding real facts based on the given relations.

Our triple facts follow the Closed World Assumption (CWA). This means that in a relation group about [Central America], such as:
('Central America', 'location.location.contains', [query_entity]),[query_entity] is ['La Amistad International Park']
we assume that only "La Amistad International Park" is contained by Central America, and by default, any other entity is not contained by Central America.

There are two examples for you to study. Please give the answer following the instruction of example strictly, and doesn't need any addition information.
Example1:
input:
{ 
    "Question": "what is the area that are part of Central America and the currency used in the country is United States Dollar",
    "Student_answer": "United States Virgin Islands",
    "Guess":"The student may not know Whether United States Virgin Islands uses the United States Dollar.",
    "Topic_entity":["United States Virgin Islands"]
    
}
Triple facts:
For Guess 'The student may not know Whether United States Virgin Islands uses the United States Dollar.' prepare some facts about 'which currency the United States Virgin Islands use.':
([query_entity], finance.currency.countries_used, United States Virgin Islands),[query_entity] is ['United States Dollar']
([currency], finance.currency.countries_used, United States Virgin Islands),[query_entity] is ['United States Dollar']

output:
From the triple facts, it can be seen that the currency used in United States Virgin Islands is the United States Dollar. So There is no discrepancy between the student's knowledge and the facts.
{ 
    "Contradictions": {
        "student_knowledge":"The United States Virgin Islands uses the United States Dollar.",
        "real_fact":"The United States Virgin Islands uses the United States Dollar."
    }
}
Example2:
input:
{ 
    "Question": "what is the area that are part of Central America and the currency used in the country is United States Dollar",
    "Student_answer": "United States Virgin Islands",
    "Guess":"The student may not know which countries are included in Central America.",
    "Topic_entity":['Central America']
}
Triple facts:
(Central America, location.location.contains, [query_entity]),[query_entity] is ['Costa Rica', 'Guatemala', 'Gran Colombia', 'Honduras', 'El Salvador', 'Belize', 'Panama', 'La Amistad International Park', 'Condominios Panorama Life Torre I']
([query_entity], location.location.containedby, Central America),[query_entity] is ['Costa Rica', 'Guatemala', 'Gran Colombia', 'Honduras', 'El Salvador', 'Belize', 'Panama', 'La Amistad International Park', 'Condominios Panorama Life Torre I']

output:
From the triple facts, it can be seen that ['Costa Rica', 'Guatemala', 'Gran Colombia', 'Honduras', 'El Salvador', 'Belize', 'Panama', 'La Amistad International Park', 'Condominios Panorama Life Torre I'] is in Central America. So United States Virgin Islands is not in Central America.
{ 
    "Contradictions": {
        "student_knowledge":"The United States Virgin Islands is in Central America.",
        "real_fact":"The United States Virgin Islands is not in Central America, ['Costa Rica', 'Guatemala', 'Gran Colombia', 'Honduras', 'El Salvador', 'Belize', 'Panama', 'La Amistad International Park', 'Condominios Panorama Life Torre I'] is in Central America."
    }
}

Here is the task，you should keep the json format and obey the CWA: 
#You should generate the Contradictions using a chain-of-thought approach. 
#You should generate only based on the facts I provide, and not use any of your own knowledge.
#Do not use markdown format.
input: 
"""

contradictions_iter_prompt = """You will be given a question, its correct answer, the student's answer and some triple facts selected from knowlegde graph. You are a teacher. After comparing the student's answer with the correct answer, you need to complete the following task for me.

The "Contradictions" section contains the previous teacher's analysis of the student's understanding of a specific topic entity and the corresponding real facts. Based on the previous analysis, you are now required to analyze the student's understanding of a new topic entity (Topic_entity), and identify the corresponding real facts using the given triple facts. Then, integrate this new analysis into the previous result to produce the final version.

There is an example for you to study. Please give the answer following the instruction of example strictly, and doesn't need any addition information.
input:
{ 
    "Question": "what is the area that are part of Central America and the currency used in the country is United States Dollar",
    "Correct_answer": "Panama",
    "Student_answer": "United States Virgin Islands",
    "Contradictions": {
        "student_knowledge":"The United States Virgin Islands use United States Dollar as their currency",
        "real_fact":"The United States Virgin Islands and Panama use United States Dollar as their currency"
    },
    "Guess":"The student does not know which continent the United States Virgin Islands geographically belongs to.",
    "Topic_entity":"United States Virgin Islands"
}
Triple facts:
For Guess 'The student does not know what currency is used in Panama' prepare some facts about 'Information about the currency used in Panama.':
(United States Virgin Islands, location.country.currency_used, [query_entity]),[query_entity] is ['United States Dollar']
([query_entity], finance.currency.countries_used, United States Virgin Islands),[query_entity] is ['United States Dollar']
For Guess 'The student does not know which continent the United States Virgin Islands geographically belongs to.' prepare some facts about 'Information about the currency used in Panama.':
(United States Virgin Islands, location.location.containedby, [query_entity]),[query_entity] is ['North America', 'Americas', 'United States, with Territories', 'Virgin Islands']

output:{ 
    "Contradictions": {
        "student_knowledge":"The United States Virgin Islands use United States Dollar as their currency. United States Virgin Islands is in Central America",
        "real_fact":"The United States Virgin Islands and Panama both use United States Dollar as their currency. Panama is in Central America. United States Virgin Islands is not in Central America"
    }
}
Here is the task，you should keep the json format: 
#You should generate the Contradictions using a chain-of-thought approach. For example, you should generate:"The city that hosted the 2008 Olympic Games is Beijing, and Beijing is located in China,"rather than simply stating:"China hosted the 2008 Olympic Games."
#Do not use markdown format.
input: 
"""

cfqs_generate_prompt = """I will provide you with a question, and the student's answer. I will also provide the contradictions between the student's answer and the official answer, along with an analysis of the student's knowledge mastery.

Here, CFQS refers to Counterfactual Questions, which are designed under the hypothetical assumption that the student's answer is correct. The purpose is to guide the student through relevant follow-up questions to reflect on and identify contradictions in their own response.

Rules:
The CFQS must only focus on the contradiction between the student's understanding and the provided facts.
The CFQS must explicitly include all entities involved in the contradiction.
The format of the CFQS should be: "If answer is [student_answer]," followed by one or more questions (CQ). Each CQ must not include [student_answer], must not replicate the phrasing of the original question, and must address only one knowledge point.
If a suitable CFQS cannot be generated, output "None".

Here are three examples for you to study. Please give the answer following the instruction of example strictly, and doesn't need any addition information.
example1:
input:
{ 
    "Question": "Where is the city that hosted the 1960 Summer Olympics located?",
    "Student_answer": "Hokkaido",
    "Contradictions": {
        "student_knowledge": "Hokkaido hosted the 1960 Summer Olympics",
        "real_fact": "Rome hosted the 1960 Summer Olympics"
    }
}
output:
{ 
    "CFQS":{
        "content":"If answer is Hokkaido, Which edition of the Summer Olympic Games was held in Rome?",
        "explanation":"If the student can answer the CFQS correctly. He will find that Rome hosted the 1960 Summer Olympics. Therefore, this cfqs can guide the student to reflect that maybe Hokkaido is the wrong answer."
    }
}
example2:
input:
{ 
    "Question": "what language is spoken in the country that contains Nord-Ouest Department today?",
    "Student_answer": "Sheko Language",
    "Contradictions": {
        "student_knowledge":"Ethiopia contains Nord-Ouest Department. The language spoken in Ethiopia is Sheko Language",
        "real_fact":"Ethiopia do not contain Nord-Ouest Department, Haiti contains Nord-Ouest Department. The language spoken in Haiti is French",
    }
}
output:
{ 
    "CFQS":{
        "content":"If answer is Sheko Language, What are the administrative divisions of Haiti? What language is spoken in Haiti?",
        "explanation":"If the student can correctly answer our CFQS, he will find that Haiti contains Nord-Ouest Department and the language spoken in Haiti is French. Therefore, this cfqs can guide the student to reflect that French may be the right answer."
    }
}

example3:
input:
{ 
    "Question": "what is the area that are part of Central America and the currency used in the country is United States Dollar",
    "Student_answer": "United States Virgin Islands",
    "Contradictions": {
        "student_knowledge":"The United States Virgin Islands use United States Dollar as their currency and United States Virgin Islands is in Central America",
        "real_fact":"The United States Virgin Islands and Panama both use United States Dollar as their currency, and Panama is in Central America. United States Virgin Islands is not in Central America"
    }
}
output:
{ 
    "CFQS":{
        "content":"If answer is United States Virgin Islands, Which countries are included in Central America? What currency does Panama use?",
        "explanation":"If the student can answer the CFQS correctly. He will find that Panama is in Central America and use United States Dollar as their currency. Therefore, this cfqs can guide the student to reflect that maybe Panama is the correct answer."
    }
}

Here is the task，you should keep the json format. Make sure that your output obey the rule: 
#Do not use markdown format.
input: 
"""


top5_prompt = """You will be given a question, its correct answer, the student's answer, and a entity list. Please choose the top-3 most relevant entity.
There is an example for you to study. Please give the answer following the instruction of example strictly, and doesn't need any addition information.

#Here is the example:
example input:
Question: what is the area that are part of Central America and the currency used in the country is United States Dollar,
Correct_answer: Panama.
Student_answer: United Sates Virgin Islands.
Triple:('United States Dollar', 'finance.currency.countries_used', ['Palau', 'Guam', 'Northern Mariana Islands', 'United States Virgin Islands', 'Netherlands', 'United States of America', 'Kingdom of the Netherlands', 'Federated States of Micronesia', 'Bonaire', 'Caribbean special municipalities of the Netherlands', 'Ecuador', 'Zimbabwe', 'American Samoa', 'Marshall Islands', 'Turks and Caicos Islands', 'El Salvador', 'Puerto Rico', 'Timor-Leste', 'Panama', 'British Virgin Islands'])
Entity_list: ['Palau', 'Guam', 'Northern Mariana Islands', 'United States Virgin Islands', 'Netherlands', 'United States of America', 'Kingdom of the Netherlands', 'Federated States of Micronesia', 'Bonaire', 'Caribbean special municipalities of the Netherlands', 'Ecuador', 'Zimbabwe', 'American Samoa', 'Marshall Islands', 'Turks and Caicos Islands', 'El Salvador', 'Puerto Rico', 'Timor-Leste', 'Panama', 'British Virgin Islands']
example output:
["Panama", "United Sates Virgin Islands", "El Salvador"]
Here is the task，make sure the entity you chose is the top-3 most relevant to the Question and answers:
"""


search_related_prompt = """You will be given a question and the Topic entity. 
I collect the triples from knowledge graph that are formatted as ([Topic entity], Relation, [Entity]), or its reverse ([Entity], Reverse_Relation, [Topic entity]).
Please rate the triples that are most has relation A with the Question and answers and given the top-4 most relevant triples.
There is an example for you to study. Please give the answer following the instruction of example strictly, and doesn't need any addition information.

#Here is the example:
Question: what is the area that are part of Central America and the currency used in the country is United States Dollar,
[Topic entity]: ['United States Virgin Islands'],
Triple: [Topic entity], Relation, [Entity]
Relations: ['location.location.containedby', 'location.location.contains', 'location.location.events', 'location.location.geolocation', 'location.location.people_born_here', 'location.location.time_zones', 'location.statistical_region.population', 'sports.sports_team_location.teams', 'topic_server.population_number', 'base.aareas.schema.administrative_area.administrative_parent', 'base.biblioness.bibs_location.country', 'base.biblioness.bibs_location.loc_type', 'government.governmental_jurisdiction.governing_officials', 'government.governmental_jurisdiction.government_bodies', 'location.administrative_division.country', 'location.administrative_division.fips_10_4_region_code', 'location.administrative_division.first_level_division_of', 'location.administrative_division.iso_3166_2_code', 'user.avh.default_domain.ellerdale_topic.ellerdale_id', 'base.ontologies.ontology_instance.equivalent_instances', 'location.country.capital', 'location.country.currency_used', 'location.country.national_anthem', 'base.aareas.schema.administrative_area.adjectival_form', 'base.aareas.schema.administrative_area.pertinent_type']
Triple: [Entity], Reverse_Relation, [contradiction Entity]
Reverse_Relations: ['location.postal_code.country', 'organization.organization.geographic_scope', 'base.mapcentral.fgdc_identification.place_keyword_s', 'film.film.country', 'language.human_language.main_country', 'location.location.containedby', 'location.location.contains', 'music.release.region', 'people.deceased_person.place_of_death', 'people.person.nationality', 'people.person.place_of_birth', 'people.place_lived.location', 'sports.sports_team.location', 'time.event.locations', 'time.time_zone.locations_in_this_time_zone', 'base.aareas.schema.administrative_area.administrative_children', 'base.biblioness.bibs_location.country', 'broadcast.broadcast.area_served', 'film.film_festival.location', 'base.conservationaction.documented_priority_species.location', 'base.usnationalparks.us_national_park.state', 'location.adjoining_relationship.adjoins', 'base.ontologies.ontology_instance_mapping.freebase_topic', 'base.wordnet.synset.equivalent_topic', 'finance.currency.countries_used', 'location.country.administrative_divisions', 'location.country.first_level_divisions']
Answer:
{
    "Relation1": {
        "form":"tail",
        "relation": "location.location.containedby",
        "fact-text":"United States Virgin Islands is part of [Entity]",
        "description": "This triple indicates which team emerged as the champion of the 2014 World Series, providing crucial evidence for validating the correct answer."
    },
    "Relation2": {
        "form": "head",
        "relation": "finance.currency.countries_used",
        "fact-text": "[Entity] is used in United States Virgin Islands",
        "description": "This triple confirms that the currency condition of the question is met by [Entity]."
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
I collect the triples from knowledge graph that are formatted as ([Topic Entity], Relation, [Entity]), or its reverse ([Entity], Reverse_Relation, [Topic Entity]).
Please rate the triples that contributes to the Question and [Topic Entity] and given the top-3 most relevant triples.
And then please analysis whether each triple is directly related to solve the question step by step.
If yes, please describe the triple using natural language which must contains [Topic Entity] and [Entity].
There is an example for you to study. Please give the answer following the instruction of example strictly, and doesn't need any addition information.

#Here is the example:
Question: Who played the Character Dorothy in a film?
Topic Entity: Character Dorothy
Triple: [Topic Entity], Relation, [Entity]
Relations: common.topic.article; fictional_universe.fictional_character.character_created_by; film.film_character.portrayed_in_films; book.book_character.appears_in_book
Triple: [Entity], Reverse_Relation, [Topic Entity]
Reverse_Relations: film.performance.character; theater.theater_role.role; book.book.characters; tv.regular_tv_appearance.character; theater.play.characters; media_common.quotation.spoken_by_character
Answer: 
Triple 1: [Entity], film.performance.character, Character Dorothy
This triple connects the performances (and thus the actors) to the character Dorothy. This makes it straightforward to identify who played Dorothy in various performances. We have known the facts that The actor [Entity] played the character Dorothy based on this triple. The result is formatted as JSON format,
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
Here is the task:
"""

cot_prompt = """First I give you some examples, you study the way the example answers the question, and then you answer the question in relation to the description I give you of that way.

Here are the examples:

Q: What state is home to the university that is represented in sports by George Washington Colonials men's basketball?
A: First, the education institution has a sports team named George Washington Colonials men's basketball in is George Washington University , Second, George Washington University is in Washington D.C. The answer is {Washington, D.C.}.

Q: Who lists Pramatha Chaudhuri as an influence and wrote Jana Gana Mana?
A: First, Bharoto Bhagyo Bidhata wrote Jana Gana Mana. Second, Bharoto Bhagyo Bidhata lists Pramatha Chaudhuri as an influence. The answer is {Bharoto Bhagyo Bidhata}.

Q: Who was the artist nominated for an award for You Drive Me Crazy?
A: First, the artist nominated for an award for You Drive Me Crazy is Britney Spears. The answer is {Jason Allen Alexander}.

You need to think step by step and answer the question below. First you need to give your reasoning steps. And then give your the most concise answer behind the reasoning steps in the form 'The answer is {your answer}'.You just need to answer one.
Here is the question:
"""
