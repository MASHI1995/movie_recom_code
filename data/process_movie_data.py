import json
import os
import random

# 读取total.json
total_file = 'total.json'
output_dir = '../knowledge-demo-server/data'

os.makedirs(output_dir, exist_ok=True)

with open(total_file, 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"读取到 {len(data)} 条三元组数据")

# 收集所有实体和关系
entities = set()
relations = set()
triples = []

for item in data:
    head, relation, tail = item
    # 将head和tail转换为字符串
    head = str(head)
    tail = str(tail)
    relation = str(relation)
    
    entities.add(head)
    entities.add(tail)
    relations.add(relation)
    triples.append((head, relation, tail))

print(f"共 {len(entities)} 个实体，{len(relations)} 种关系，{len(triples)} 个三元组")

# 生成entity2id.txt
entity2id = {entity: idx for idx, entity in enumerate(sorted(entities))}
with open(os.path.join(output_dir, 'entity2id.txt'), 'w', encoding='utf-8') as f:
    for entity, idx in entity2id.items():
        f.write(f"{entity}\t{idx}\n")

print(f"entity2id.txt 生成完成，共 {len(entity2id)} 个实体")

# 生成relation2id.txt
relation2id = {relation: idx for idx, relation in enumerate(sorted(relations))}
with open(os.path.join(output_dir, 'relation2id.txt'), 'w', encoding='utf-8') as f:
    for relation, idx in relation2id.items():
        f.write(f"{relation}\t{idx}\n")

print(f"relation2id.txt 生成完成，共 {len(relation2id)} 种关系")

# 打乱数据并分割
random.shuffle(triples)

total = len(triples)
train_size = int(total * 0.8)
valid_size = int(total * 0.1)

train_data = triples[:train_size]
valid_data = triples[train_size:train_size + valid_size]
test_data = triples[train_size + valid_size:]

print(f"数据分割: 训练集 {len(train_data)}, 验证集 {len(valid_data)}, 测试集 {len(test_data)}")

# 写入train.txt
with open(os.path.join(output_dir, 'train.txt'), 'w', encoding='utf-8') as f:
    for head, relation, tail in train_data:
        f.write(f"{head}\t{relation}\t{tail}\n")

print(f"train.txt 生成完成")

# 写入valid.txt
with open(os.path.join(output_dir, 'valid.txt'), 'w', encoding='utf-8') as f:
    for head, relation, tail in valid_data:
        f.write(f"{head}\t{relation}\t{tail}\n")

print(f"valid.txt 生成完成")

# 写入test.txt
with open(os.path.join(output_dir, 'test.txt'), 'w', encoding='utf-8') as f:
    for head, relation, tail in test_data:
        f.write(f"{head}\t{relation}\t{tail}\n")

print(f"test.txt 生成完成")

print("\n所有数据文件已生成到 knowledge-demo-server/data/ 目录")
