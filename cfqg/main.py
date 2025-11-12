from utils import *
from func import *
from cfqs_func import *
import argparse
from tqdm import tqdm
import json
import re
from collections import defaultdict
from itertools import product


parser = argparse.ArgumentParser()
parser.add_argument("--max_depth", type=int,
                    default=5, help="the max depth of iteration.")
parser.add_argument("--max_length", type=int,
                    default=256, help="the max length of LLMs output.")
parser.add_argument("--temperature", type=int,
                    default=0.1, help="the temperature")
parser.add_argument("--max_tokens", type=int,
                    default=1024, help="the max length of LLMs output.")
parser.add_argument("--LLM_type", type=str,
                    default="gpt-4-turbo", help="base LLM model.")
parser.add_argument("--api_keys", type=str,
                    default="your api key", help="if the LLM_type is gpt-3.5-turbo, gpt-4 or GLM, you need add your own openai/GLM api keys.")
parser.add_argument("--api_base", type=str,
                    default="your api base", help="if the LLM_type is Llama, you need give the api base.")

args = parser.parse_args()
with open('../data/CWQ_CFQ.json',encoding='utf-8') as f:
    datas = json.load(f)

print(f"Start Running on CWQ_CFQ dataset.") 

for data in tqdm(datas):
    try:
        topic_entity = {}
        question = data["question"]
        gold_ans = data["answer"]
        topic_entity1 = data["topic_entity"]
        stu_ans = data["stu_ans"]
        _,s_v = list(stu_ans.items())[0]
        ques_q = {
            'Question': question,              
            'Student_answer': s_v
        }
        topic_entity.update(topic_entity1)
        topic_entity.update(stu_ans)
        relation_map = defaultdict(set)
        type_map = defaultdict(set)
        type_sparql_map = defaultdict(set)
        for item in topic_entity:
            if len(relation_map) == 0:
                stack_id = len(relation_map)
                relation_group = []
                while relation_group == []:
                    relation_group = select_relation(item, question, args)
                relation_map[stack_id].update(relation_group)
                type_map[item] = stack_id
                type_sparql_map[stack_id] = get_type(item)
            else:
                relation_group = []
                while relation_group == []:
                    relation_group = select_relation(item, question, args)
                entity_type = type_Classify(item,type_sparql_map)
                if entity_type == "others":
                    stack_id = len(relation_map)
                    relation_map[stack_id].update(relation_group)
                    type_map[item] = stack_id
                    type_sparql_map[stack_id] = get_type(item)
                else:
                    relation_map[entity_type].update(relation_group)
                    type_map[item] = entity_type
        Information_repo = ""
        triples_store = []
        CFQS_list = [] 
        contradictions = {}
        flag = True
        sc = []
        for round in range(args.max_depth):
            new_ques = ques_q.copy()
            next_entity,guess_info = generate_guess(new_ques,Information_repo,args)
            guess = json.loads(guess_info)["Guess"]
            if guess == "":
                break
            if next_entity == []:
                break
            topic_entity_cur = {}
            for entity in next_entity:
                next_entity_id = entity_name2id(entity)[0]
                topic_entity_cur[next_entity_id] = entity
                if next_entity_id not in topic_entity:
                    relation_group = []
                    relation_group = select_relation(next_entity_id, guess, args)
                    entity_type = type_Classify(next_entity_id,type_sparql_map)
                    if entity_type == "others":
                        stack_id = len(relation_map)
                        relation_map[stack_id].update(relation_group)
                        type_map[next_entity_id] = stack_id
                        type_sparql_map[stack_id] = get_type(next_entity_id)    
                    else:
                        relation_map[entity_type].update(relation_group)    
                        type_map[next_entity_id] = entity_type  
                    topic_entity[next_entity_id] = entity
                else:
                    relation_group = select_relation(next_entity_id, guess, args)
                    relation_map[type_map[next_entity_id]].update(relation_group)
                    
            relation_map_cur = {type_map[k]: relation_map[type_map[k]] for k in topic_entity_cur if type_map[k] in relation_map}
            relation_nd_map = nd_count(relation_map,topic_entity)   
            evidence_info = generate_evidence(guess_info,args)
            evidence = json.loads(evidence_info)["info"]
            sparql_g = generate_sparql2(evidence,relation_map_cur,topic_entity,relation_nd_map,args)
            info_str = f"For Guess '{guess}' prepare some facts about '{evidence}':\n"
            for k,v in sparql_g.items():
                sparql = v["Sparql_sentence"]
                triple = v["Triples"]
                entity_set = e_sparql(sparql)
                entity_set = [x for x in entity_set if id2entity_name_or_type(x) != "UnName_Entity"]
                if len(entity_set) > 15:
                    entity_set = get_limited_sample(entity_set)
                    
                entity_set = [id2entity_name_or_type(x) for x in entity_set]
                
                if len(entity_set) == 0:
                    continue
                
                if triple not in triples_store:
                    info_str += triple + ",[query_entity] is " + str(entity_set) +   "\n"  

                    sub_triples = re.findall(r'\(.*?\)', triple)  
                    a = "|".join(entity_set)
                    for sub in sub_triples:                            
                        sc_c = sub.replace("[query_entity]",a).strip("()")
                        result = [item.strip() for item in sc_c.split(",")]
                        sc.append(result)
                triples_store.append(triple)
            Information_repo = Information_repo + info_str
            new_ques.update(contradictions)
            new_ques.update(json.loads(guess_info))
            if flag:
                contradictions = guess2contradictions(Information_repo,new_ques,args,flag)
                flag = False
            else:
                contradictions = guess2contradictions(Information_repo,new_ques,args,flag)
            new_ques = ques_q.copy()
            new_ques.update(contradictions)
            cfqs_info = generate_cfqs(new_ques,args)
            cfqs = cfqs_info["CFQS"]
            if cfqs == "None":
                CFQS_list.append([])
            else:
                CFQS_list.append(cfqs["content"])
        manager.save()
        result = {}
        result["question"] = question
        result["stu_answer"] = s_v
        result["answer"] = gold_ans
        result["Sl"] = data["Sl"]
        result["Sq"] = data["Sq"]
        result["Sc"] = sc
        result["CFQS"] = CFQS_list

        with open(f"cfqsresult.jsonl",'a',encoding='utf-8') as f:
            json_str = json.dumps(result, ensure_ascii=False)
            f.write(json_str + "\n")
    except Exception as e:
        print(e)
        continue



