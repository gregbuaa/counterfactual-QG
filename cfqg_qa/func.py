
from utils import *
from SPARQLWrapper import SPARQLWrapper, JSON
import re
from prompt import *
from promptcfq import *
from EntityMappingManager import *
import random

SPARQLPATH = "your freebase api "


manager = EntityMappingManager()


sparql_relation = """\nPREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT ?relation\nWHERE {\n  ns:%s ?relation ns:%s .\n}"""
sparql_head2relations = """\nPREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT ?relation\nWHERE {\n  ns:%s ?relation ?x .\n}"""
sparql_head2tail = """PREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT ?Entity\nWHERE {\nns:%s ns:%s ?Entity .\n}""" 
sparql_tail2relations = """\nPREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT ?relation\nWHERE {\n  ?x ?relation ns:%s .\n}"""
sparql_tail2head = """PREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT ?Entity\nWHERE {\n?Entity ns:%s ns:%s .\n}""" 
sparql_id = """PREFIX ns: <http://rdf.freebase.com/ns/>\nSELECT DISTINCT ?tailEntity\nWHERE {\n  {\n    ?entity ns:type.object.name ?tailEntity .\n    FILTER(?entity = ns:%s)\n  }\n  UNION\n  {\n    ?entity <http://www.w3.org/2002/07/owl#sameAs> ?tailEntity .\n    FILTER(?entity = ns:%s)\n  }\n}"""
sparql_name = """PREFIX ns: <http://rdf.freebase.com/ns/>\nselect distinct ?entity\nwhere { \n  ?entity ns:type.object.name "%s"@en.\n}"""
sparql_1p_path = """SELECT ?p WHERE {\n  <http://rdf.freebase.com/ns/%s> ?p <http://rdf.freebase.com/ns/%s> .\n}"""
sparql_2p_path = """SELECT ?p1 ?n1 ?p2 WHERE {\n  <http://rdf.freebase.com/ns/%s> ?p1 ?n1 .\n  ?n1 ?p2 <http://rdf.freebase.com/ns/%s> .\n}
"""
sparql_3p_path = """SELECT ?p1 ?n1 ?p2 ?n2 ?p3 WHERE {\n  <http://rdf.freebase.com/ns/%s> ?p1 ?n1 .\n  ?n1 ?p2 ?n2 .\n  ?n2 ?p3 <http://rdf.freebase.com/ns/%s> .\n}
"""
sparql_np_path = """SELECT %s WHERE {\n  <http://rdf.freebase.com/ns/%s> %s <http://rdf.freebase.com/ns/%s> .\n}
"""
sparql_type = """SELECT ?type WHERE {
  <http://rdf.freebase.com/ns/%s> <http://rdf.freebase.com/ns/type.object.type> ?type .
}
"""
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


def execurte_sparql(sparql_query):
    sparql = SPARQLWrapper(SPARQLPATH)
    sparql.setQuery(sparql_query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    return results["results"]["bindings"]

def replace_relation_prefix(triplets):
    return [triplet['relation']['value'].replace("http://rdf.freebase.com/ns/","") for triplet in triplets]

def simplify_question(question, known_facts, topic_entities, args):
    if len(known_facts) == 0:
        known_facts = ["None"]
    
    prompt = simplify_question_prompt + "Context: " + ' '.join(known_facts) + "\nComplex Question: " + question + "\nTopic entities: " + '; '.join([f"{entity['entity_name']}" for entity in topic_entities]) + "\nAnalysis: "
    result_txt = run_llm(prompt, args.temperature, args.max_tokens, args.api_keys, args.api_base, args.LLM_type)
    

    if not result_txt:
        return False, {}
    
    pattern = r'{[^{}]*}'
    matches = re.findall(pattern, result_txt)
    if len(matches)==0:
         return False, {}
    
    subquestion_json = {}
    for match in matches:
        try:
            subquestion_json = json.loads(match)
            if 'sub-question' in subquestion_json:
                break
        except Exception as e:
            continue

    if len(subquestion_json) == 0:
        return False, {}
    
    if 'topic-entity' in subquestion_json:
        subquestion_json['entity_id'] = topic_entities[0]['entity_id']
        subquestion_json['topic-entity'] = topic_entities[0]['entity_name']
    else:
        return False, {}
    return True, subquestion_json

def abandon_rels(relation):
    if relation == "type.object.type" or relation == "type.object.name" or relation.startswith("common.") or relation.startswith("freebase.") or "sameAs" in relation:
        return True


def convert_defaultdict_set(obj):
    return {k: list(v) for k, v in obj.items()}



def search_question(question,relation_map,topic_entity, args):
    Information_repo = []
    task_str = "\n[question]:" + question + "\nThe following is a set of relations you can use:\n" + json.dumps(convert_defaultdict_set(relation_map)) +"\nSome entity IDs you can use in the query:\n" + json.dumps(topic_entity)
    try_num = 0
    while try_num < 2:
        try_num += 1
        prompt = generate_sparql_prompt  + task_str  #generate_sparql_prompt2 may be better on some llm like deepseek v3
        result_text = run_llm(prompt, args.temperature, args.max_tokens, args.api_keys, args.api_base, args.LLM_type)
        start_idx = result_text.find('{')  
        end_idx = result_text.rfind('}') 
        matches = result_text[start_idx:end_idx+1]
        sparql_g = json.loads(matches)
        for k,v in sparql_g.items():
            sparql = v["Sparql_sentence"]   
            facts_text = v["Facts-text"]
            entity_set = e_sparql(sparql)

            if len(entity_set) > 15:
                entity_set = entity_set[:15]

            if len(entity_set) == 0:
                continue
            
            try_num += 1
            result = {
                "facts-text": facts_text,
                "entity_set": entity_set
            }
            entity_text_prompt = entity_text_generate_prompt + "text: " + question + facts_text + "\nAnalyse: "
            text = run_llm(entity_text_prompt, args.temperature, args.max_tokens, args.api_keys, args.api_base, args.LLM_type)
            if text:
                try:

                    text = text.split('{')[1]
                    text = text.split('}')[0]
                    text = '{' + text + '}'
                    result['entity_text'] = json.loads(text)['analysis']     
                except (IndexError, json.JSONDecodeError):
                    result['entity_text'] = "" 
            if result not in Information_repo:
                Information_repo.append(result)


    return Information_repo

def search_all_entity(relation, head_entity_ids, direction):
    all_entities = []
    if direction == "head":
        sparql_extract_head =  sparql_head2tail % (head_entity_ids, relation)
    else:
        sparql_extract_head =  sparql_tail2head % (head_entity_ids, relation)
    head_entity_search = execurte_sparql(sparql_extract_head)
    for item in head_entity_search:
        all_entities.append(item['Entity']['value'].replace("http://rdf.freebase.com/ns/",""))
    return all_entities

def relations_search(entity_id, direction="head"):
    sparql_relations = sparql_head2relations if direction == "head" else sparql_tail2relations
    head_relations = []
    sparql_extract_head =  sparql_relations % (entity_id)
    head_relation_search = execurte_sparql(sparql_extract_head)
    head_relation_search = replace_relation_prefix(head_relation_search)
    for relation in head_relation_search:
        if not abandon_rels(relation):
            if relation not in head_relations:
                head_relations.append(relation)
    return head_relations

def answer_question(orginal_question, question_queue,relation_map,type_map,type_sparql_map,topic_entity, args):
    has_explore_entity = [] 
    current_count = 0
    all_path = [] 
    path = []
    max_current = args.max_depth * len(question_queue)

    while len(question_queue) > 0:

        if current_count > max_current:
                break
        
        current_count += 1
        print("\ncurrent_count:" ,current_count)
        current_question = question_queue.pop(0)
        print("current_question:", current_question['question'])

        cur_topic_entities = current_question['topic_entity']
        print("current_topic_entity:", cur_topic_entities)

        if cur_topic_entities[0]['entity_id'] in has_explore_entity:
            current_count -= 1
            continue
        
        cur_known_facts = current_question['known_facts']
        print("current_facts:", cur_known_facts)

        all_path.append(current_question)

        simplify_sign, subquestion_json = simplify_question(orginal_question, cur_known_facts, cur_topic_entities, args)

        has_explore_entity.append(cur_topic_entities[0]['entity_id'])
        if simplify_sign:

            if 'sufficient' in subquestion_json and subquestion_json['sufficient'].lower() == 'true':
                break
            head_entity_name = subquestion_json['topic-entity']
            head_entity_ids = subquestion_json['entity_id']

            if head_entity_ids not in topic_entity:
                relation_group = []
                relation_group = select_relation(head_entity_ids, subquestion_json['sub-question'], args)
                entity_type = type_Classify(head_entity_ids,type_sparql_map)
                if entity_type == "others":
                    stack_id = len(relation_map)
                    relation_map[stack_id].update(relation_group)
                    type_map[ head_entity_ids] = stack_id
                    type_sparql_map[stack_id] = get_type(head_entity_ids)    
                else:
                    relation_map[entity_type].update(relation_group)    
                    type_map[ head_entity_ids] = entity_type  
                topic_entity[ head_entity_ids] = head_entity_name
                
                    

            subfacts_json = search_question(subquestion_json['sub-question'],relation_map,topic_entity, args)

            for subfacts in subfacts_json:
                if subfacts['entity_set'][0] in has_explore_entity:
                    continue
                if subfacts in path:
                    continue
                path.append(subfacts)

                next_question = orginal_question
                next_known_facts = cur_known_facts
                replace_entity = '[' + subfacts['entity_set'][0] + ']'    
                next_known_facts.append('Q:' + subquestion_json['sub-question'].replace('[query_entity]',replace_entity) + ' Known Facts: ' + subfacts['facts-text'].replace('[query_entity]',replace_entity) + subfacts['entity_text'].replace('[query_entity]',replace_entity))
                next_topic_entity = []
                next_topic_entity.append({'entity_id': subfacts['entity_set'][0], 'entity_name': '[' + subfacts['entity_set'][0] + ']'})

                a = {
                    'question': next_question,
                    'known_facts': next_known_facts,
                    'topic_entity': next_topic_entity,
                    'triplets': []
                }
                question_queue.append(a)
                         
                                    
    return current_count ,path


def process_string(s):

    if s.startswith('[') and s.endswith(']'):
        inner = s[1:-1]
        return id2entity_name_or_type(inner)
    else:
        return s


def save_2_wo_process(question,path,file_name,count):
    dict = {"question":question, "path": path, "count": count}
    with open("./{}_wo_process.jsonl".format(file_name),"a", encoding='utf-8') as outfile:
        json_str = json.dumps(dict, ensure_ascii=False)
        outfile.write(json_str + "\n")

def save_2_w_process(question,path,count,file_name):
    dict = {"question":question, "path": path, "count": count}
    with open("{}_w_process.jsonl".format(file_name),"a", encoding='utf-8') as outfile:
        json_str = json.dumps(dict, ensure_ascii=False)
        outfile.write(json_str + "\n")

def get_wo_path(filename):
    datas = []
    with open(filename,encoding='utf-8') as f:
        for i, line in enumerate(f):
            try:
                datas.append(json.loads(line))
            except json.JSONDecodeError as e:
                print(f"Line {i+1} failed: {e}")
    return datas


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


def entity_name2id(entity_name,c = True):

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

def ids2labels(id_lists):

    result = []
    for id_list in id_lists:
        search_result = id2entity_name_or_type(id_list)
        if search_result != 'UnName_Entity':
            result.append(search_result)
    return result

def get_triplet(path,entity):

    if path['from'] == 'Relation':
        if '[' in path['head_name']:
            triplet = f"({entity[path['head_id']]},{path['relation']},{entity[path['entity_set'][0]]})"
        else:
            triplet = f"({path['head_name']},{path['relation']},{entity[path['entity_set'][0]]})"
    else:
        if '[' in path['head_name']:
            triplet = f"({entity[path['entity_set'][0]]},{path['relation']},{entity[path['head_id']]})"
        else:
            triplet = f"({entity[path['entity_set'][0]]},{path['relation']},{path['head_name']})"
    return triplet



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
   
    
def prepare_dataset_for_eval(dataset_name):
    if dataset_name == 'cwq':
        with open('./data/cwq.json',encoding='utf-8') as f:
            datas = json.load(f)
        question_string = 'machine_question'
    elif dataset_name == 'webqsp':
        with open('./data/WebQSP.json',encoding='utf-8') as f:
            datas = json.load(f)
        question_string = 'RawQuestion'
    elif dataset_name == 'graliqa':
        with open('../data/graliqa.json',encoding='utf-8') as f:
            datas = json.load(f)
        question_string = 'question'
    elif dataset_name == 'simpleqa':
        with open('./data/SimpleQA.json',encoding='utf-8') as f:
            datas = json.load(f)    
        question_string = 'question'
    elif dataset_name == 'our_datas:':
        with open('./data/CWQ-QQA.json',encoding='utf-8') as f:
            datas = json.load(f)    
        question_string = 'question'
    else:
        print("dataset not found, you should pick from {cwq, webqsp, grailqa, simpleqa, our_datas}.")
        exit(-1)
    return datas, question_string