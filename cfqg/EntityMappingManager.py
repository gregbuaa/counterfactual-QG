import json
import os

class EntityMappingManager:
    def __init__(self,
                 mapping_path='entity_mapping.json',
                 reverse_path='entity_reverse_mapping.json'):
        self.mapping_path = mapping_path
        self.reverse_path = reverse_path
        self.entity_mapping = {}
        self.entity_reverse_mapping = {}
        self.updated_entries = []

        self.temp_entries = set()
        self.temp_mapping = {}
        self.temp_reverse_mapping = {}

        self._load()

    def _load(self):

        if os.path.exists(self.mapping_path):
            with open(self.mapping_path, 'r', encoding='utf-8') as f:
                self.entity_mapping = json.load(f)

        if os.path.exists(self.reverse_path):
            with open(self.reverse_path, 'r', encoding='utf-8') as f:
                self.entity_reverse_mapping = json.load(f)

    def get_by_mid(self, mid):
        if mid in self.entity_mapping:
            return self.entity_mapping[mid]
        if mid in self.temp_mapping:
            return self.temp_mapping[mid]
        return None

    def get_by_name(self, name):
        if name in self.entity_reverse_mapping:
            return self.entity_reverse_mapping[name]
        if name in self.temp_reverse_mapping:
            return self.temp_reverse_mapping[name]
        return None

    def update(self, mid, name):
        
        if mid in self.entity_mapping or name in self.entity_reverse_mapping:

            temp_mid = f"{mid}__TEMP"
            temp_name = f"{name}__TEMP"
            self.temp_mapping[temp_mid] = temp_name
            self.temp_reverse_mapping[temp_name] = temp_mid
 
            self.temp_entries.add(temp_mid)

        
        else:        
            self.entity_mapping[mid] = name
            self.entity_reverse_mapping[name] = mid
            self.updated_entries.append((mid, name))


    def save(self):
        mapping = {k: v for k, v in self.entity_mapping.items()}
        reverse = {k: v for k, v in self.entity_reverse_mapping.items()}
        
        with open(self.mapping_path, 'w', encoding='utf-8') as f:
            json.dump(mapping, f, ensure_ascii=False, indent=2)
        with open(self.reverse_path, 'w', encoding='utf-8') as f:
            json.dump(reverse, f, ensure_ascii=False, indent=2)

    def save1(self):
        self.save()
        if self.updated_entries:
            for mid, name in self.updated_entries:
                print(f"  - {mid} → {name}")


