from utils import *
from SPARQLWrapper import SPARQLWrapper, JSON
import re
from prompt import *
from prompt import *
from EntityMappingManager import *
SPARQLPATH =  "your freebase api "

manager = EntityMappingManager()

sparql_relation = """\nPREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT ?relation\nWHERE {\n  ns:%s ?relation ns:%s .\n}"""
sparql_head2relations = """\nPREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT ?relation\nWHERE {\n  ns:%s ?relation ?x .\n}"""
sparql_head2tail = """PREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT ?Entity\nWHERE {\nns:%s ns:%s ?Entity .\n}"""
sparql_tail2relations = """\nPREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT ?relation\nWHERE {\n  ?x ?relation ns:%s .\n}"""
sparql_tail2head = """PREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT ?Entity\nWHERE {\n?Entity ns:%s ns:%s .\n}"""
sparql_id = """PREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT DISTINCT ?tailEntity\nWHERE {\n  {\n    ?entity ns:type.object.name ?tailEntity .\n    FILTER(?entity = ns:%s)\n  }\n  UNION\n  {\n    ?entity <http://www.w3.org/2002/07/owl#sameAs> ?tailEntity .\n    FILTER(?entity = ns:%s)\n  }\n}"""
sparql_name = """PREFIX ns: <http://rdf.freebase.com/ns/>\nselect distinct ?entity\nwhere { \n  ?entity ns:type.object.name "%s"@en.\n}"""
sparql_1p_path = """SELECT ?p WHERE {\n  <http://rdf.freebase.com/ns/%s> ?p <http://rdf.freebase.com/ns/%s> .\n}"""
sparql_2p_path = """SELECT ?p1 ?n1 ?p2 WHERE {\n  <http://rdf.freebase.com/ns/%s> ?p1 ?n1 .\n  ?n1 ?p2 <http://rdf.freebase.com/ns/%s> .\n}"""
sparql_3p_path = """SELECT ?p1 ?n1 ?p2 ?n2 ?p3 WHERE {\n  <http://rdf.freebase.com/ns/%s> ?p1 ?n1 .\n  ?n1 ?p2 ?n2 .\n  ?n2 ?p3 <http://rdf.freebase.com/ns/%s> .\n}"""
sparql_np_path = """SELECT %s WHERE {\n  <http://rdf.freebase.com/ns/%s> %s <http://rdf.freebase.com/ns/%s> .\n}"""
sparql_type = """SELECT ?type WHERE {\n  <http://rdf.freebase.com/ns/%s> <http://rdf.freebase.com/ns/type.object.type> ?type .\n}"""
sparql_head2tail2 = """PREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT ?tailEntity\nWHERE {\nns:%s ns:%s ?tailEntity .\n}"""
sparql_tail2head2 = """PREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT ?headEntity\nWHERE {\n?headEntity ns:%s ns:%s .\n}"""

def execurte_sparql(sparql_query):
    sparql = SPARQLWrapper(SPARQLPATH)
    sparql.setQuery(sparql_query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    return results["results"]["bindings"]

def replace_relation_prefix(triples):
    return [triple['relation']['value'].replace("http://rdf.freebase.com/ns/","") for triple in triples]

def abandon_rels(relation):
    if relation == "type.object.type" or relation == "type.object.name" or relation.startswith("common.") or relation.startswith("freebase.") or "sameAs" in relation:
        return True

def id2entity_name_or_type(entity_id):
    name = manager.get_by_mid(entity_id)
    if name != None:
        return name
    else:
        sparql_query = sparql_id % (entity_id, entity_id)
        sparql = SPARQLWrapper(SPARQLPATH)
        sparql.setQuery(sparql_query)
        sparql.setReturnFormat(JSON)
        try:
            results = sparql.query().convert()
            if len(results["results"]["bindings"]) == 0:
                return "UnName_Entity"
            else:
                result = results["results"]["bindings"][0]['tailEntity']['value']
                manager.update(entity_id,result)
                return result
        except Exception as e:
            print(entity_id)
            return "UnName_Entity"

def entity_name2id(entity_name):
    mid = manager.get_by_name(entity_name)
    if mid != None:
        return [mid]
    else:
        sparql_query = sparql_name % (entity_name)
        sparql = SPARQLWrapper(SPARQLPATH)
        sparql.setQuery(sparql_query)
        sparql.setReturnFormat(JSON)
        results = sparql.query().convert()
        if len(results["results"]["bindings"]) == 0:
            return ["UnId_Entity"]
        else:
            bindings = results.get("results", {}).get("bindings", [])
            ids = []
            for binding in bindings:
                uri = binding.get("entity", {}).get("value", "")
                if uri:
                    entity_id = uri.rsplit('/', 1)[-1]
                    ids.append(entity_id)
            return ids
