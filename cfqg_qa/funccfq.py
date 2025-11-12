from utils import *
from SPARQLWrapper import SPARQLWrapper, JSON
import re
from promptcfq import *
from func import *
from ast import literal_eval
import random


def convert_defaultdict_set(obj):
    return {k: list(v) for k, v in obj.items()}



def safe_eval_triplet(triplet_str):
    parts = triplet_str.strip("()").split(",")
    fixed_parts = []
    for part in parts:
        part = part.strip()
        fixed_parts.append(f'"{part}"')
    fixed_str = "(" + ", ".join(fixed_parts) + ")"
    return literal_eval(fixed_str)


def search_all_entity2(relation, head_entity_ids, direction):
    all_entities = []
    if direction == "head":
        sparql_extract_head =  sparql_head2tail % (head_entity_ids, relation)
    else:
        sparql_extract_head =  sparql_tail2head % (head_entity_ids, relation)
    head_entity_search = execurte_sparql(sparql_extract_head)
    for item in head_entity_search:
        all_entities.append(item['Entity']['value'].replace("http://rdf.freebase.com/ns/",""))

    return [id2entity_name_or_type(i) if i.startswith('m') else i for i in all_entities]


def find_path(head_entity_ids, tail_entity_ids):
    sparql_query = sparql_1p_path % (head_entity_ids, tail_entity_ids)
    sparql = SPARQLWrapper(SPARQLPATH)
    sparql.setQuery(sparql_query)
    sparql.setReturnFormat(JSON)
    
    results = sparql.query().convert()
    triples = []
    if len(results["results"]["bindings"]) != 0:
        r,entity = extract_multi_hop(head_entity_ids, tail_entity_ids,results)
        for t in r:
            triples.append(t)   
        for en in entity:
            print(id2entity_name_or_type(en))
        return 1,entity,triples 
    
    else:
        i = 1
        while True:
            if i >= 3:
                return 0,[head_entity_ids, tail_entity_ids],[]
            a,b = generate_variables(i)    
            sparql_query = sparql_np_path % (a, head_entity_ids, b, tail_entity_ids)
            sparql.setQuery(sparql_query)
            results = sparql.query().convert()
            if len(results["results"]["bindings"]) != 0:
                r,entity = extract_multi_hop(head_entity_ids, tail_entity_ids,results)
                for t in r:
                    triples.append(t)
   
                for en in entity:
                    print(id2entity_name_or_type(en))
                return 1,entity,triples 
            else:
                i += 1
                continue
  
def hop_2(relation_map,r):
    hop_2 = []
    for path in r:
        l = len(path)
        if l >= 2:
            if path[0][1] in relation_map:
                hop_2.append((path[0][1],path[1][1]))
    return hop_2

  
def find_path2(head_entity_ids, tail_entity_ids):
    sparql_query = sparql_1p_path % (head_entity_ids, tail_entity_ids)

    sparql = SPARQLWrapper(SPARQLPATH)

    sparql.setQuery(sparql_query)
    
    sparql.setReturnFormat(JSON)

    results = sparql.query().convert()
    if len(results["results"]["bindings"]) != 0:
        r,entity = extract_multi_hop2(head_entity_ids, tail_entity_ids,results)
  
        for en in entity:
            a = id2entity_name_or_type(en)
        return 1,entity,r
    
    else:
        i = 1
        while True:
            if i >= 3:
                return 0,[head_entity_ids, tail_entity_ids],[]
            a,b = generate_variables(i)    
            sparql_query = sparql_np_path % (a, head_entity_ids, b, tail_entity_ids)
            sparql.setQuery(sparql_query)
            results = sparql.query().convert()
            if len(results["results"]["bindings"]) != 0:
                r,entity = extract_multi_hop2(head_entity_ids, tail_entity_ids,results)
   
                for en in entity:
                    a = id2entity_name_or_type(en)
                return 1,entity,r
            else:
                i += 1
                continue       
            
def extract_multi_hop2(head_entity_ids, tail_entity_ids, data):
    head_entity_name = id2entity_name_or_type(head_entity_ids)
    tail_entity_name = id2entity_name_or_type(tail_entity_ids)
    results = []
    entities = set()
    entities.add(head_entity_ids)
    for binding in data["results"]["bindings"]:
        path = []
        current_entity = head_entity_name

        if len(binding) == 1:
            p = extract_local_r(binding["p"]["value"])
            results.append((head_entity_name, p, tail_entity_name))
            results.append(path)
            continue
            
        i = 1
        while True:
            p_key = f"p{i}"
            n_key = f"n{i}"

            if p_key not in binding:
                break

            p = extract_local_r(binding[p_key]["value"])

            if n_key not in binding:
                break
            n = extract_local(binding[n_key]["value"])

            path.append((current_entity, p, n))
            current_entity = n
            entities.add(n)  
            i += 1

        if f"p{i}" in binding:
            p = extract_local_r(binding[f"p{i}"]["value"])
            path.append((current_entity, p, tail_entity_name))

        results.append(path)

    entities.add(tail_entity_ids)
    return results,list(entities)           
               

def generate_variables(i):
    a_parts = []
    b_parts = []

    for j in range(1, i + 1):
        a_parts.append(f"?p{j}")
        a_parts.append(f"?n{j}")
    a_parts.append(f"?p{i+1}")
    a = ' '.join(a_parts)

    #  ?p1 ?n1 .
    b_parts.append(f"?p1 ?n1 .")

    for j in range(1, i):
        b_parts.append(f"?n{j} ?p{j+1} ?n{j+1} .")
        
    b_parts.append(f"?n{i} ?p{i+1}")
    b = '\n  '.join(b_parts)

    return a, b                        


def extract_multi_hop(head_entity_ids, tail_entity_ids, data):
    head_entity_name = id2entity_name_or_type(head_entity_ids)
    tail_entity_name = id2entity_name_or_type(tail_entity_ids)
    results = []
    entities = set()
    entities.add(head_entity_ids)
    for binding in data["results"]["bindings"]:
        path = []
        current_entity = head_entity_name

        if len(binding) == 1:
            p = extract_local_r(binding["p"]["value"])
            results.append((head_entity_name, p, tail_entity_name))
            results.extend(path)
            continue
            
        i = 1
        while True:
            p_key = f"p{i}"
            n_key = f"n{i}"
            if p_key not in binding:
                break

            p = extract_local_r(binding[p_key]["value"])


            if n_key not in binding:
                break
            n = extract_local(binding[n_key]["value"])

            path.append((current_entity, p, n))
            current_entity = n
            entities.add(n)  
            i += 1

        if f"p{i}" in binding:
            p = extract_local_r(binding[f"p{i}"]["value"])
            path.append((current_entity, p, tail_entity_name))

        results.extend(path)

    entities.add(tail_entity_ids)
    return results,list(entities)


def extract_local(uri):
    return uri.split("/")[-1]

def extract_local_r(uri):
    return uri.split("/")[-1]


def head2tail(head,relation):
    sparql_query = sparql_head2tail % (head,relation)
    sparql = SPARQLWrapper(SPARQLPATH)
    sparql.setQuery(sparql_query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    all_entities = []
    for item in results["results"]["bindings"]:
        all_entities.append(item['Entity']['value'].replace("http://rdf.freebase.com/ns/",""))

    return [id2entity_name_or_type(i) if i.startswith('m') else i for i in all_entities]

def head2tail2(head,relation):
    sparql_query = sparql_head2tail % (head,relation)
    sparql = SPARQLWrapper(SPARQLPATH)
    sparql.setQuery(sparql_query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    all_entities = []
    for item in results["results"]["bindings"]:
        all_entities.append(item['Entity']['value'].replace("http://rdf.freebase.com/ns/",""))

    return all_entities

def head2tail(head,relation):
    sparql_query = sparql_head2tail % (head,relation)
    sparql = SPARQLWrapper(SPARQLPATH)
    sparql.setQuery(sparql_query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    all_entities = []
    for item in results["results"]["bindings"]:
        all_entities.append(item['Entity']['value'].replace("http://rdf.freebase.com/ns/",""))

    return [id2entity_name_or_type(i) if i.startswith('m') else i for i in all_entities]

def tail2head(tail,relation):
    sparql_query = sparql_tail2head % (relation,tail)
    sparql = SPARQLWrapper(SPARQLPATH)
    sparql.setQuery(sparql_query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    all_entities = []
    for item in results["results"]["bindings"]:
        all_entities.append(item['Entity']['value'].replace("http://rdf.freebase.com/ns/",""))

    return [id2entity_name_or_type(i) if i.startswith('m') else i for i in all_entities]

def tail2head2(tail,relation):
    sparql_query = sparql_tail2head % (relation,tail)
    sparql = SPARQLWrapper(SPARQLPATH)
    sparql.setQuery(sparql_query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    all_entities = []
    for item in results["results"]["bindings"]:
        all_entities.append(item['Entity']['value'].replace("http://rdf.freebase.com/ns/",""))

    return all_entities
        
