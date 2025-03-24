from nltk import BigramAssocMeasures, BigramCollocationFinder
import jieba
import numpy as np
from nltk import FreqDist
import math
from collections import Counter

class entropy_calculate:
    def __init__(self, corpus):
        self.corpus = corpus

    def calculate_Bigram(self,text):
        # 这个是试图计算输入文段的词级别的Bigram熵。
        words = jieba.cut(text)
        bigram_measures = BigramAssocMeasures()
        finder = BigramCollocationFinder.from_words(words)
        H_Bigram = sum(-p * np.log2(p) for p in finder.score_ngrams(bigram_measures.raw_freq))
        return H_Bigram
    
    def calculate_zi_entropy(self,text):
        # 这个是计算输入文段的单字熵。
        fd = FreqDist(text)
        total = len(text)
        H_zi = -sum((count/total) * math.log2(count/total) for char, count in fd.items())
        return H_zi
    


        