import json
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


embedder = SentenceTransformer('your model') #we use all-MiniLM-L6-v2
ave_kf = 0
count_kf = 0
count_rt = 0
count_cd = 0

def triple_to_text(triple):
    if len(triple) < 3:
        return str(triple)
    else:
        return f"{triple[0]} {triple[1]} {triple[2]}"

def func(t1, t2):
    text1 = triple_to_text(t1)
    text2 = triple_to_text(t2)
    vecs = embedder.encode([text1, text2], convert_to_tensor=False)
    sim = cosine_similarity(vecs[0].reshape(1, -1), vecs[1].reshape(1, -1))[0][0]
    return 1 - sim 

def normalize_relation_path(path_str):
    parts = path_str.lower().split('.')  
    parts = [p.strip().replace('_', ' ') for p in parts]
    parts.sort()  
    return ' '.join(parts)

def func2(path1, path2):
    text1 = normalize_relation_path(path1)
    text2 = normalize_relation_path(path2)
    vecs = embedder.encode([text1, text2], convert_to_tensor=False)
    sim = cosine_similarity([vecs[0]], [vecs[1]])[0][0]
    return sim

def is_match(sl,sc):
    for triplet in sc:
        if len(triplet) == 3:
            count = 0
            if func2(sl[1], triplet[1]) < 0.95:
                continue
            if (sl[0] in triplet[0] or triplet[0] in sl[0]) or (sl[0] in triplet[2] or triplet[2] in sl[0]):
                count += 1
            if (sl[2] in triplet[0] or triplet[0] in sl[2]) or (sl[2] in triplet[2] or triplet[2] in sl[2]):
                count += 1
            if count == 1:
                return True
        else:
            if sl[1] in str(triplet) and sl[0] in str(triplet):
                return True
            if sl[1] in str(triplet) and sl[2] in str(triplet):
                return True
    return False


def process_data(data, k=0.8):
    global ave_kf,count_kf,count_rt,count_cd
    a = {}
    a["question"] = data["question"]
    a["answer"] = data["answer"]
    a["stu_ans"] = data["stu_answer"]
    a["Sq"] = data["Sq"]
    a["Sl"] = data["Sl"]
    a["Sc"] = data["Sc"]
    

    # ======
    cfqs = data.get('CFQS', [])
    last_cfqs = cfqs[-1] if cfqs else ''
    a["cfqs"] = last_cfqs
    answer_in_cfqs = data["stu_answer"] in last_cfqs
    sl = data['Sl']
    match = is_match(sl,data['Sc'])
    a["RT"] = 1 if (answer_in_cfqs and match) else 0
    if last_cfqs == '':
        a["RT"] = 3
    if a["RT"] == 1:
        count_rt += 1
    # ======
    tc_func_min = {}
    for tc in data["Sc"]:
        min_r = min(func(tc, tq) for tq in data["Sq"])
        tc_func_min[tuple(tc)] = min_r
        
    below_k_count = sum(1 for v in tc_func_min.values() if v < k)
    q = below_k_count / len(data["Sc"]) if data["Sc"] else 0
    a["KF"] = round(q, 4)
    ave_kf += a["KF"]
    if a["KF"] > 0.2:
        count_kf += 1
    # ======
    match_dict = {}
    for tc in data["Sc"]:
        if len(tc)<3:
            continue
        matched = any(
            tc[1] == tq[1] or 
            (tc[0] == tq[0] and tc[2] == tq[2]) or 
            (tc[0] == tq[2] and tc[2] == tq[0])
            for tq in data["Sq"]
        )
        match_dict[tuple(tc)] = 1 if matched else 0

    n1 = sum(1 for v in match_dict.values() if v == 1)
    n2 = sum(1 for v in match_dict.values() if v == 0)
    a["CD"] = n2
    if a["CD"] > 0:
        count_cd += 1
    return a


path = 'your result'

with open(path, 'r', encoding='utf-8') as file:
    dataset = []
    for line in file:
        line = line.strip()
        if line:  
            json_obj = json.loads(line)
            dataset.append(json_obj)
 

results = []
suc = 0
for data in dataset:
    if data["Sc"] == []:
        continue
    suc += 1
    result = process_data(data, k=0.3)
    results.append(result)

count = 0
print(ave_kf/200)
for a in results:
    if a["RT"] == 1 and a["KF"] > 0.3 and a["CD"] > 0:
        count += 1
        
        
# print(path)
# print(count)   
# print(suc)
print(
    f"rt:  {count_rt/suc:.3g}\n"
    f"kf:  {count_kf/suc:.3g}\n"
    f"cd:  {count_cd/suc:.3g}\n"
    f"good: {count/suc:.3g}"
)

with open("result.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=4, ensure_ascii=False)