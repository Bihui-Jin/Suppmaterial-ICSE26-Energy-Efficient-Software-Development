from pprint import pprint
import numpy as np
from tqdm import tqdm
import json
from nltk.tokenize import sent_tokenize, word_tokenize
from gensim import models
from collections import Counter
import pandas as pd
from multiprocessing.dummy import Pool as ThreadPool
from nltk.stem import WordNetLemmatizer, SnowballStemmer
from nltk.stem.porter import *
import gensim
import gensim.corpora as corpora
from gensim.models import CoherenceModel
from gensim.utils import simple_preprocess
from gensim.parsing.preprocessing import STOPWORDS
import spacy
import nltk
import unicodedata
import html
from bs4 import BeautifulSoup

nltk.download('wordnet')
nlp = spacy.load("en_core_web_trf")


def lemmatize_stemming(text):
    stemmer = SnowballStemmer('english')
    return stemmer.stem(WordNetLemmatizer().lemmatize(text, pos='v'))

def preprocess(text):
    custom_stopwords = {
        "work", "way", "like", "want", "need", "know", "run", "current", "question",
        "connect", "possible", "different", "thank", "change", "second", "problem",
        "look", "start", "write", "help", "example", "follow", "think", "method", "well",
        "level", "result", "turn", "base", "create", "solution", "case", "set",
        "get", "understand", "project", "best", "issue", "idea", "=", "\\n", '%','\n'
    }
    special_chars = set("!@#$%^&*()_+[]{};:'\",.<>/?\\|`~=-")
    doc = nlp(text)
    
    result = []
    for token in doc:
        lemma = token.lemma_.lower()
        if token.is_punct or token.is_stop or token.like_num or token.is_space or token.text in custom_stopwords and len(token) > 2:
            continue
        if any(ch in special_chars for ch in token.text):
            continue
        result.append(lemma)
    return result


df = pd.read_excel('/so-energy/data_process/matched_2629.xlsx')
mask = ((df['l1'] != df['l2']) & ((df['l1'] + df['l2'] + df['l3']) >= 2)) | ((df['l1'] == 1) & (df['l2'] == 1))
documents = df[mask]

from tqdm import tqdm
tqdm.pandas()
processed_docs = (documents['Title'] + '\n'+ documents['Body']).progress_map(preprocess)

import pickle
# with open('/so-energy/LDA/processed_docs.pickle', 'rb') as handle:
#     processed_docs = pickle.load(handle)

with open('processed_docs.pickle', 'wb') as handle:
    pickle.dump(processed_docs, handle, protocol=pickle.HIGHEST_PROTOCOL)


dictionary = gensim.corpora.Dictionary(processed_docs)

bow_corpus = [dictionary.doc2bow(doc) for doc in processed_docs]

output_path = "corpus.mm"
gensim.corpora.MmCorpus.serialize(output_path, bow_corpus)

def jaccard_similarity(topic_1, topic_2):
    """
    Derives the Jaccard similarity of two topics

    Jaccard similarity:
    - A statistic used for comparing the similarity and diversity of sample sets
    - J(A,B) = (A ∩ B)/(A ∪ B)
    - Goal is low Jaccard scores for coverage of the diverse elements
    """
    intersection = set(topic_1).intersection(set(topic_2))
    union = set(topic_1).union(set(topic_2))
                    
    return float(len(intersection))/float(len(union))

output_path = "/so-energy/LDA/corpus.mm"
mm = gensim.corpora.MmCorpus(output_path)

idea_topic_num_list=[]
for tune in tqdm(range(100)):
    num_topics = list(range(101)[1:])
    # print(num_topics)
    LDA_models = {}
    LDA_topics = {}
    for i in tqdm(num_topics):
        LDA_models[i] = gensim.models.LdaMulticore(mm, num_topics=i, id2word=dictionary, passes=20, workers=30, alpha='asymmetric', eta='symmetric')
        shown_topics = LDA_models[i].show_topics(num_topics=i, 
                                                 num_words=10,
                                                 formatted=False)
        LDA_topics[i] = [[word[0] for word in topic[1]] for topic in shown_topics]

    LDA_stability = {}
    for i in range(0, len(num_topics)-1):
        jaccard_sims = []
        for t1, topic1 in enumerate(LDA_topics[num_topics[i]]): # pylint: disable=unused-variable
            sims = []
            for t2, topic2 in enumerate(LDA_topics[num_topics[i+1]]): # pylint: disable=unused-variable
                sims.append(jaccard_similarity(topic1, topic2))    

            jaccard_sims.append(sims)    

        LDA_stability[num_topics[i]] = jaccard_sims

    mean_stabilities = [np.array(LDA_stability[i]).mean() for i in num_topics[:-1]]    

    coherences = [CoherenceModel(model=LDA_models[i], texts=processed_docs, dictionary=dictionary, coherence='c_v').get_coherence()\
                  for i in num_topics[:-1]]

    num_keywords = 10
    coh_sta_diffs = [coherences[i] - mean_stabilities[i] for i in range(num_keywords)[:-1]] # limit topic numbers to the number of keywords
    coh_sta_max = max(coh_sta_diffs)
    coh_sta_max_idxs = [i for i, j in enumerate(coh_sta_diffs) if j == coh_sta_max]
    ideal_topic_num_index = coh_sta_max_idxs[0] # choose less topics in case there's more than one max
    ideal_topic_num = num_topics[ideal_topic_num_index]
    idea_topic_num_list.append(ideal_topic_num)

    with open('idea_topic_num_list.pickle', 'wb') as handle:
        pickle.dump(idea_topic_num_list, handle, protocol=pickle.HIGHEST_PROTOCOL)

print(len(LDA_models))
print(idea_topic_num_list)
print('Mode: ',max(set(idea_topic_num_list), key=idea_topic_num_list.count))
print('Average: ', sum(idea_topic_num_list)/len(idea_topic_num_list))