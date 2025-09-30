from dotenv import dotenv_values
import sqlite3
import random
import json
import h5pickle as h5py
import os
from torch.utils.data import Dataset, DataLoader
import numpy as np

env = dotenv_values()
dataset_path = env['MBHM_DATASET']
data_path = f'{dataset_path}/data.hdf5' #频谱数据
meta_path = f'{dataset_path}/metadata.sqlite'
cache_path = f'{dataset_path}/dataset.json'
corpus_path = f'{dataset_path}/corpus.json'

def get_ref_ids():
    '''
    查询metadata.sqlite
    return ref_ids, 返回正常振动{condition_id1:[file_id1,file_id2,...]}
    '''
    conn = sqlite3.connect(meta_path)
    cursor = conn.cursor()
    cursor.execute('SELECT condition_id, file_id FROM file_info WHERE label = 0')
    ref_data = cursor.fetchall()
    conn.close()
    ref_ids = {}
    for condition_id, file_id in ref_data:
        if condition_id not in ref_ids:
            ref_ids[condition_id] = []
        ref_ids[condition_id].append(file_id)
    return ref_ids 

def create_cache_dataset():
    '''
    数据集分类，分为train,val,test
    只筛选和正常振动数据的条件相同振动数据
    保存文件为dataset.json，格式为{'train':[[file_id, ref_id, label],...], 'val':[[file_id, ref_id, label],...], 'test':[[file_id, ref_id, label],...]}
    '''
    ref_ids = get_ref_ids()
    conn = sqlite3.connect(meta_path)
    cursor = conn.cursor()
    cursor.execute('SELECT condition_id, file_id, label FROM file_info')
    data = cursor.fetchall()
    conn.close()

    dataset_info = {}
    for subset in ['train', 'val', 'test']:
        dataset_info[subset] = []

    now_num = 0
    for condition_id, file_id, label in data:
        if condition_id in ref_ids:
            c_ids = ref_ids[condition_id]
            r_ids = []
            for i in range(3):
                r_ids.append(random.choice(c_ids))
            if now_num % 10 < 7:
                subset = 'train'
            elif now_num % 10 < 9:
                subset = 'val'
            else:
                subset = 'test'
            for r_id in r_ids:
                dataset_info[subset].append([file_id, r_id, label])
            now_num += 1

    with open(cache_path, 'w') as f:
        json.dump(dataset_info, f)


def load_cache_dataset():
    '''
    加载dataset.json
    return dataset_info, {'train':[[file_id, ref_id, label],...], 'val':[[file_id, ref_id, label],...], 'test':[[file_id, ref_id, label],...]}
    '''
    if not os.path.exists(cache_path):
        create_cache_dataset()
    with open(cache_path, 'r') as f:
        dataset_info = json.load(f)
    return dataset_info

class VibDataset(Dataset):
    def __init__(self, subset_info):
        '''
        args:
            subset_info: [[file_id, ref_id, label],...]
        '''
        self.subset_info = subset_info
        self.data = h5py.File(data_path, 'r')['vibration']

    def __len__(self):
        return len(self.subset_info)

    def __getitem__(self, idx):
        '''
        return:
            data: np.array([query_data, ref_data]), shape: (2, 24000)
            label: 0 | 1 |...| 9
        '''
        file_id, ref_id, label = self.subset_info[idx]
        data = self.data[file_id]
        ref = self.data[ref_id]
        data = np.array([data, ref])
        return data, label


def get_datasets():
    '''
    return:
        train_dataset: [[file_id, ref_id, label],...]
        val_dataset: [[file_id, ref_id, label],...]
        test_dataset: [[file_id, ref_id, label],...]
    '''
    dataset_info = load_cache_dataset()
    train_dataset = VibDataset(dataset_info['train'])
    val_dataset = VibDataset(dataset_info['val'])
    test_dataset = VibDataset(dataset_info['test'])
    return train_dataset, val_dataset, test_dataset

def get_loaders(batch_size, num_workers):
    '''
    return:
        train_loader: DataLoader
        val_loader: DataLoader
        test_loader: DataLoader
    '''
    train_set, val_set, test_set = get_datasets()
    train_loader = DataLoader(train_set, batch_size=batch_size, num_workers=num_workers, shuffle=True)
    val_loader = DataLoader(val_set, batch_size=batch_size, num_workers=num_workers, shuffle=True, drop_last=False)
    test_loader = DataLoader(test_set, batch_size=batch_size, num_workers=num_workers, shuffle=True, drop_last=False)
    return train_loader, val_loader, test_loader


class CorpusDataset:
    def __init__(self):
        '''
        读取corpus.json和data.hdf5
        '''
        self.vib_data = h5py.File(data_path, 'r')['vibration']
        self.corpus = json.load(open(corpus_path, 'r'))

    def __len__(self):
        return len(self.corpus)

    def __getitem__(self, idx):
        '''
        return:
            sample_id: int, corups.json中的id
            label_id: int
            vib: np.array([query_data, ref_data]), shape: (2, 24000)
            instruction: str
            response: str
        '''
        corpus_data = self.corpus[idx]
        sample_id = corpus_data['id']
        instruction = corpus_data['instruction']
        response = corpus_data['response']
        ref_id = corpus_data['ref_id']
        vib_id = corpus_data['vib_id']
        ref_data = self.vib_data[ref_id]
        vib_data = self.vib_data[vib_id]
        vib = np.array([vib_data, ref_data])
        label_id = corpus_data['label_id']
        return sample_id, label_id, vib,  instruction, response


if __name__ == '__main__':
    a, b, c = get_loaders(100, 10)
    print(len(a))
    for sample in a:
        print(sample[0].shape, sample[1].shape)
        print(sample[0].max(), sample[0].min())
        break