import random
import numpy as np
import codecs
import operator
import json

import pandas as pd

from transE import data_loader, entity2id, relation2id

# 存储电影标题列表
title_list = []

# 初始化电影标题列表
def init_title_list():
    global title_list
    # 从entity2id.txt中读取实体
    with open('data/entity2id.txt', 'r', encoding='utf-8') as f:
        lines = f.readlines()
        for line in lines:
            parts = line.strip().split('\t')
            if len(parts) == 2:
                entity = parts[0]
                # 将所有实体都加入标题列表，后续会在model.py中过滤
                title_list.append(entity)

# 初始化
init_title_list()
print(f"加载了 {len(title_list)} 个实体")

total_title_dict = {}

def dataloader(entity_file, relation_file, test_file):
    # entity_file: entity \t embedding
    entity_dict = {}
    relation_dict = {}
    test_triple = []

    with codecs.open(entity_file) as e_f:
        lines = e_f.readlines()
        for line in lines:
            entity, embedding = line.strip().split('\t')
            embedding =eval(embedding)
            # embedding = json.loads(embedding)
            entity_dict[entity] = embedding

    with codecs.open(relation_file) as r_f:
        lines = r_f.readlines()
        for line in lines:
            relation, embedding = line.strip().split('\t')
            # embedding = json.loads(embedding)
            embedding = eval(embedding)
            relation_dict[relation] = embedding

    with codecs.open(test_file, 'r', encoding='utf-8') as t_f:
        lines = t_f.readlines()
        for line in lines:
            triple = line.strip().split('\t')
            if len(triple) != 3:
                continue
            h_ = entity2id[triple[0]]
            t_ = entity2id[triple[2]]
            r_ = relation2id[triple[1]]

            test_triple.append(tuple((h_, t_, r_)))

    return entity_dict, relation_dict, test_triple


def distance(h, r, t):
    h = np.array(h)
    r = np.array(r)
    t = np.array(t)
    s = h + r - t
    return np.linalg.norm(s)

id2entity = {}
with open('data/entity2id.txt', 'r', encoding='utf-8') as f1:
    lines1 = f1.readlines()
    for line in lines1:
        line = line.strip().split('\t')
        if len(line) != 2:
            continue
        id2entity[line[1]] = line[0]

def cosine_similarity(a, b):
    """
    计算余弦相似度。
    参数:
        a: 数组，表示一个向量
        b: 数组，表示另一个向量
    返回值:
        一个浮点数，表示a和b之间的余弦相似度
    """
    dot_product = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    return dot_product / (norm_a * norm_b)


class Test:
    def __init__(self, entity_dict, relation_dict, test_triple, train_triple, isFit=True):
        self.entity_dict = entity_dict
        self.relation_dict = relation_dict
        self.test_triple = test_triple
        self.train_triple = train_triple
        self.isFit = isFit

        self.hits10 = 0
        self.mrr = 0

        self.relation_hits10 = 0
        self.relation_mean_rank = 0

    def rank(self,entity_,rel_):
        id2entity = {}
        for li in entity2id:
            id2entity[entity2id[li]] = li
        if entity_ in entity2id:
            entity_id = entity2id[entity_]
        else:
            return []

        if rel_ in relation2id:
            relation_id = relation2id[rel_]
        else:
            return []

        rank_tail_dict = {}

        for entity in self.entity_dict.keys():
            corrupted_tail = [entity_id, entity, relation_id]

            if corrupted_tail[0] not in self.entity_dict or corrupted_tail[1] not in self.entity_dict:
                continue

            if self.isFit:
                if corrupted_tail not in self.train_triple:
                    h_emb = self.entity_dict[corrupted_tail[0]]
                    r_emb = self.relation_dict[corrupted_tail[2]]
                    t_emb = self.entity_dict[corrupted_tail[1]]
                    rank_tail_dict[tuple(corrupted_tail)] = distance(h_emb, r_emb, t_emb)
            else:
                h_emb = self.entity_dict[corrupted_tail[0]]
                r_emb = self.relation_dict[corrupted_tail[2]]
                t_emb = self.entity_dict[corrupted_tail[1]]

                rank_tail_dict[tuple(corrupted_tail)] = distance(h_emb, r_emb, t_emb)

        rank_tail_sorted = sorted(rank_tail_dict.items(), key=operator.itemgetter(1))
        result_list = []
        for lin in rank_tail_sorted:
            if lin[0][1] != entity_id:
                if len(result_list)>9:
                    return result_list
                if lin[0][1] in id2entity:
                    result_list.append(id2entity[lin[0][1]])

        return result_list

def get_sim_entity(entity):
    """
    获取相似实体
    """
    entity_id_emmbeding, result_dict = [], {}
    if entity in entity2id:
        entity_id = entity2id[entity]
        if entity_id in entity_dict:
            entity_id_emmbeding = entity_dict[entity_id]
    else:
        print(f"实体 {entity} 不在entity2id中")
        return []

    if entity_id_emmbeding:
        for other_entity in entity2id:
            other_id = entity2id[other_entity]
            if entity_id != other_id:
                if other_id not in entity_dict:
                    continue
                score = cosine_similarity(entity_id_emmbeding, entity_dict[other_id])
                result_dict[other_id] = score

        sorted_list = sorted(result_dict.items(), key=lambda x: x[1],reverse=True)
        result_list = []
        for ll in sorted_list:
            if len(result_list)>9:
                break
            if ll[0] in id2entity:
                result_list.append(id2entity[ll[0]])
        print(f"相似实体: {result_list}")
        return result_list
    else:
        print(f"实体 {entity} 没有训练好的嵌入向量")
        return []


# 加载数据
_, _, train_triple = data_loader("data/")

entity_dict, relation_dict, test_triple = \
    dataloader("result/entity_50dim_batch400", "result/relation50dim_batch400",
               "data/test.txt")

print(f"加载了 {len(entity_dict)} 个实体的嵌入向量")

test = Test(entity_dict, relation_dict, test_triple, train_triple, isFit=False)


def predict(entity):
    """
    预测推荐电影
    """
    try:
        return get_sim_entity(entity)
    except Exception as e:
        print(f"预测出错: {e}")
        return []

if __name__ == '__main__':
    # 测试推荐功能
    test_entity = '7号房的礼物'
    result_list = predict(test_entity)
    print(f"推荐结果: {result_list}")
