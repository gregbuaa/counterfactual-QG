from utils import *
from SPARQLWrapper import SPARQLWrapper, JSON
import re
from prompt import *
from func import *
from ast import literal_eval
import random
from collections import defaultdict
sparql_head2r="""PREFIX ns: <http://rdf.freebase.com/ns/>

SELECT DISTINCT ?predicate
WHERE {
   ns:%s ?predicate ?subject.
}
"""
sparql_tail2r="""PREFIX ns: <http://rdf.freebase.com/ns/>

SELECT DISTINCT ?predicate
WHERE {
   ?subject ?predicate ns:%s.
}
"""


def guess2contradictions(relation_group,question_quenue,args,flag):
    task_str = json.dumps(question_quenue, ensure_ascii=False)+  '\nTriplet facts: \n' +  json.dumps(relation_group, ensure_ascii=False)
    if flag:   
        prompt = guess2contradictions_prompt + task_str
    else:
        prompt = contradictions_iter_prompt + task_str
    
    result_text = run_llm(prompt, args.temperature, args.max_tokens, args.api_keys, args.api_base, args.LLM_type)
    start_idx = result_text.find('{')  
    end_idx = result_text.rfind('}') 
    matches = result_text[start_idx:end_idx+1]
    if len(matches)==0:
         return {}
    return json.loads(matches)


def e_sparql(sparql_query):

    sparql = SPARQLWrapper(SPARQLPATH)
    sparql.setQuery(sparql_query)
    sparql.setReturnFormat(JSON)
    
    try:
        results = sparql.query().convert()
        all_entities = []
        for item in results["results"]["bindings"]:
            for key in item:
                uri = item[key]["value"]
                id_part = uri.split("/")[-1]  
                all_entities.append(id_part)
        
        return all_entities
    except Exception as e:
        return[]

def get_r(id,o):
    if o == 'head':
        sparql_query = sparql_head2r % id
    else:
        sparql_query = sparql_tail2r % id

    sparql = SPARQLWrapper(SPARQLPATH)
    sparql.setQuery(sparql_query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    all_predicates = [item["predicate"]["value"].split("/")[-1] for item in results["results"]["bindings"]]
    head_relations = []
    for relation in all_predicates:
        if not abandon_rels(relation):
            if relation not in head_relations:
                head_relations.append(relation)
    return head_relations

def get_type(entity_id):
    sparql_query = sparql_type % entity_id
    sparql = SPARQLWrapper(SPARQLPATH)
    sparql.setQuery(sparql_query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    value_list = [entry["type"]["value"].split("/")[-1] for entry in results["results"]["bindings"]]
    return value_list

def type_Classify(entity_id,type_sparql_map,threshold = 7):
    v = get_type(entity_id)
    temp = 0
    index = ""
    for key,value in type_sparql_map.items():
        common_items = set(v) & set(value)  
        count = len(common_items)
        if count > threshold and count > temp:
            temp = count
            index = key
    if index == "":
        index = "others"
    return index

def convert_defaultdict_set(obj):
    return {k: list(v) for k, v in obj.items()}


def generate_sparql(q,relation_map,id_map,args):
    task_str = "\n[info]:" + q + "\nThe following is a set of relations you can use:\n" + json.dumps(convert_defaultdict_set(relation_map)) + "\nSome entity IDs you can use in the query:\n" + json.dumps(id_map)
    prompt = evidence2query_prompt + task_str

    result_text = run_llm(prompt, args.temperature, args.max_tokens, args.api_keys, args.api_base, args.LLM_type)
    start_idx = result_text.find('{')  
    end_idx = result_text.rfind('}') 
    matches = result_text[start_idx:end_idx+1]
    return json.loads(matches)
    
def generate_sparql2(q,relation_map,id_map,relation_nd_map,args):
    sorted_items = sorted(relation_nd_map.items(), key=lambda item: item[1])
    task_str = "\n[Info]:" + q + "\nThe following is a set of relations you can use:\n" + json.dumps(convert_defaultdict_set(relation_map)) + "\nHere is the connectivity index for each relationship—the higher the number, the more entities the relationship connects. Please refer to this index as needed to assist you in selecting relationships based on your query:\n" + json.dumps(sorted_items) + "\nSome entity IDs you can use in the query:\n" + json.dumps(id_map)
    prompt = evidence2querynd_prompt + task_str

    result_text = run_llm(prompt, args.temperature, args.max_tokens, args.api_keys, args.api_base, args.LLM_type)
    start_idx = result_text.find('{')  
    end_idx = result_text.rfind('}') 
    matches = result_text[start_idx:end_idx+1]
 
    return json.loads(matches)

def generate_guess(cfqs,Information_repo,args):
    task_str = json.dumps(cfqs) + "\nTriplet facts:\n" +Information_repo
    prompt = guess_iter_prompt + task_str

    result_text = run_llm(prompt, args.temperature, args.max_tokens, args.api_keys, args.api_base, args.LLM_type)

    start_idx = result_text.find('{')  
    end_idx = result_text.rfind('}') 
    matches = result_text[start_idx:end_idx+1]
    if len(matches)==0:
        return {}
    return json.loads(matches)["Topic_entity"],matches

def generate_evidence(guess_info,args):
    task_str = json.dumps(guess_info)
    prompt = guess2evidence_prompt  + task_str
    result_text = run_llm(prompt, args.temperature, args.max_tokens, args.api_keys, args.api_base, args.LLM_type)
    match = re.search(r'\{[\s\r\n]*"info"\s*:\s*".*?"[\s\r\n]*\}', result_text, re.DOTALL)

    if match is None:
        return {}
    match_str = match.group()
    return  match_str
    
    
def generate_cfqs(c_contradictions,args):
    task_str = json.dumps(c_contradictions) 
    prompt = cfqs_generate_prompt + task_str
    result_text = run_llm(prompt, args.temperature, args.max_tokens, args.api_keys, args.api_base, args.LLM_type)
    
    start_idx = result_text.find('{')  
    end_idx = result_text.rfind('}') 
    matches = result_text[start_idx:end_idx+1]
    if len(matches)==0:
        return {}
    return json.loads(matches)

        
def select_relation(item,question,args):
    head_relations = []
    tail_relations = []

    relavent_relations = set()

    head_entity_ids = item

    item_name = id2entity_name_or_type(item)


    head_relations = get_r(head_entity_ids, "head")

    tail_relations = get_r(head_entity_ids, "tail")

    prompt = search_prune_prompt + "\nQuestion: " + question  +   '\n[Topic entity]:' + item_name + \
            '\nTriplet: [Topic Entity], Relation, [Entity]' + '\nRelations: ' + '; '.join(head_relations) + \
            '\nTriplet: [Entity], Reverse_Relation, [Topic Entity]\nReverse_Relations: ' + '; '.join(tail_relations) + \
            '\nAnswer: '
    
    result_text = run_llm(prompt.replace("'", '"'), args.temperature, args.max_tokens, args.api_keys, args.api_base, args.LLM_type)

    if not result_text:
        return []
    
    pattern = r"{[^{}]*}"
    matches = re.findall(pattern, result_text)

    if len(matches)==0:
        return  []
    subfact_jsons = []
    
    for match in matches:
        try:
            subfact_json = json.loads(match)
            relavent_relations.add(subfact_json["relation"])
        except Exception as e:
            continue


    if len(relavent_relations) == 0:
        return []
    
    return relavent_relations


def get_limited_sample(data_list, limit=15):
    if len(data_list) > limit:
        return random.sample(data_list, limit)
    else:
        return data_list   
    
def nd_count(relation_map,type_map):

    count_dict = defaultdict(int)
    for h_entity,v in type_map.items():

        for relation in relation_map[v]:
            entity_set = head2tail2(h_entity,relation)
            for entity in entity_set:
                if id2entity_name_or_type(entity) == "UnName_Entity":
                    continue
                else:
                    count_dict[relation] += 1

    return count_dict

#处理查询语句
import re

def extract_triples_from_sparql(sparql_query: str):
    select_match = re.search(r'SELECT\s+(.*?)\s+WHERE', sparql_query, re.DOTALL | re.IGNORECASE)
    select_vars = set()
    if select_match:
        select_vars = set(re.findall(r'\?(\w+)', select_match.group(1)))

    where_block = re.search(r'WHERE\s*{(.*?)}', sparql_query, re.DOTALL | re.IGNORECASE)
    if not where_block:
        return []

    where_content = where_block.group(1)

    triple_lines = re.findall(r'\s*(\S+)\s+(\S+)\s+(\S+)\s*\.', where_content)

    triples = []

    def format_term(term):
        term = term.strip()
        term = term.replace('ns:', '')  

        if term.startswith('?'):
            var_name = term[1:]
            if var_name in select_vars:
                return f"({var_name})"
            else:
                return 'middle_entity'
            
        return term

    for subj, pred, obj in triple_lines:
        triple = [
            format_term(subj),
            format_term(pred),
            format_term(obj)
        ]
        triples.append(triple)

    return triples


def format_result(triples):
    parts = []
    for triple in triples:
        parts.append(f"({', '.join(triple)})")
    return ', '.join(parts)


def nd_count(relation_map,type_map):

    count_dict = defaultdict(int)
    for h_entity,v in type_map.items():

        for relation in relation_map[v]:
            entity_set = head2tail2(h_entity,relation)
            for entity in entity_set:
                if id2entity_name_or_type(entity) == "UnName_Entity":
                    continue
                else:
                    count_dict[relation] += 1

    return count_dict


def head2tail2(head,relation):
    sparql_query = sparql_head2tail % (head,relation)
    sparql = SPARQLWrapper(SPARQLPATH)
    sparql.setQuery(sparql_query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    all_entities = []
    for item in results["results"]["bindings"]:
        all_entities.append(item['Entity']['value'].replace("http://rdf.freebase.com/ns/",""))
    #print(all_entities)
    return all_entities