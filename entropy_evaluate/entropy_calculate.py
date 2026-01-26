import os.path
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


from nltk import BigramAssocMeasures, BigramCollocationFinder
import jieba
import numpy as np
from nltk import FreqDist
from nltk.util import ngrams
from nltk.tokenize import word_tokenize
import math,random,copy,pickle
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.stats import entropy

class entropy_calculate:
    def __init__(self):
        self.text_list=[]
        self.data_location = "D:/data/THUCNews/THUCNews"
        self.test_location = "auto_test"
        self.tfidf_matrix = None
        self.config_dict = {} 


    def calculate_Bigram(self,text):
        # 这个是试图计算输入文段的词级别的Bigram熵。
        words = jieba.cut(text)
        bigram_measures = BigramAssocMeasures()
        # finder = BigramCollocationFinder.from_words(words) # 这一段说是不对，出来是联合概率不是条件概率
        # p_list = finder.score_ngrams(bigram_measures.raw_freq)
        # H_Bigram = sum(-p[1] * np.log2(p[1]) for p in p_list)

        # 示例修正代码
        finder = BigramCollocationFinder.from_words(words)
        bigrams = list(finder.ngram_fd.items())  # 获取Bigram频次
        unigrams = finder.word_fd               # 获取Unigram频次

        H_Bigram = 0.0
        for (w1, w2), freq in bigrams:
            p_joint = freq / finder.N           # 联合概率P(w1, w2)
            p_conditional = freq / unigrams[w1] # 条件概率P(w2|w1)
            H_Bigram -= p_joint * np.log2(p_conditional)  # 正确累加项     

        # H_Bigram = H_Bigram/ len(bigrams) # 有没有这个就是开不开平均值的区别。  # 进一步的说法，道理上貌似不应该手动除
        return H_Bigram

    def calculate_Ngram(self,text,n=2):
        # 这个是来个通用的计算Ngram的，需要选定N等于多少
        tokens = word_tokenize(text)
        
        # 生成n-grams
        n_grams = list(ngrams(tokens, n))
        
        # 统计频率
        ngram_freq = Counter(n_grams)
        prefix_freq = Counter(ngrams(tokens, n-1)) if n > 1 else Counter(tokens)
        
        # 计算条件概率
        probabilities = {}
        for gram, count in ngram_freq.items():
            prefix = gram[:-1] if n > 1 else None
            prefix_count = prefix_freq[prefix] if prefix else len(tokens)
            probabilities[gram] = count / prefix_count
        
        # 讲道理到这儿还没完事呢，应该再根据这些概率算一个熵出来，但是还没太玩明白，难顶。
        
        entropy = 0.0
        total_ngrams = len(n_grams)
        
        for ngram, count in ngram_freq.items():
            context = ngram[:-1]  # 前n-1个词作为上下文
            p_joint = count / total_ngrams  # 联合概率P(w1, w2, ..., wn)
            p_conditional = count / prefix_freq[context]  # 条件概率P(wn | w1, w2, ..., wn-1)
            
            # 熵累加项: -P(w1..wn) * log2(P(wn|w1..wn-1))
            entropy -= p_joint * math.log2(p_conditional)
        
        return entropy
        return probabilities, ngram_freq        
    
    
    def calculate_zi_entropy(self,text):
        # 这个是计算输入文段的单字熵。
        fd = FreqDist(text)
        total = len(text)
        H_zi = -sum((count/total) * math.log2(count/total) for char, count in fd.items())
        H_zi = H_zi / len(fd.items())
        return H_zi
    
    def calculate_concentration(self,text,top_percent=0.1):
        # 这个是计算输入文段的基础词频集中度

        # 分词并统计词频
        words = jieba.lcut(text)
        word_freq = Counter(words)
        total = sum(word_freq.values())
        # 降序排列
        sorted_freq = sorted(word_freq.values(), reverse=True)
        
        # 计算前N%词的累积占比
        k = int(len(sorted_freq) * top_percent)
        cumulative = sum(sorted_freq[:k])
        
        bili = cumulative / total

        return bili
    
    def calculate_tfidf_concentration(self,text_list,top_percent=0.1,model="self"):
        vectorizer = TfidfVectorizer()
        if model == "self":
            tfidf_matrix = vectorizer.fit_transform([self.preprocess(doc) for doc in text_list])
        elif model == "THUCNnews":
            # 从道理上来讲思路就有问题，这么玩的话出来两个维度，第一个是1，第二个跟demotext基本没有什么关系，就没意思了。
            tfidf_matrix = self.get_tfidf_matrix(text_list)
        # tfidf_matrix = vectorizer.fit_transform([self.preprocess(doc) for doc in text_list])
        weights = tfidf_matrix.toarray()
        
        concentrations = []
        for doc_weights in weights:
            sorted_weights = np.sort(doc_weights)[::-1]
            total = np.sum(sorted_weights)
            cutoff = int(len(sorted_weights) * top_percent)
            cumulative = np.sum(sorted_weights[:cutoff])
            concentrations.append(cumulative / total)
        
        # 文本类型	TF-IDF集中度（前10%）	特征描述
        # 冗余文本	>75%	重复性表述（如广告文案）
        # 科技论文	40%-60%	核心术语集中但分布较均衡
        # 新闻报道	55%-70%	主题关键词突出，细节分散 
        return concentrations        

    # 自定义分词与预处理

    def preprocess(self,text):
        stopwords = ["的", "了", "是","在","和","，","。","“","”","(",")"]
        return ' '.join([word for word in jieba.lcut(text) if word not in stopwords])
    
    def load_text(self,location):
        # 从特定位置读取一些text，用于生成权重
        with open(location, 'r', encoding='utf-8') as f:
            text = f.read()
        return text
    
    def get_tfidf_matrix(self,text_list,model="new"):
        if self.tfidf_matrix is None or True:
            # 如果还没有生成过TF-IDF矩阵，则生成 # 不是了，每个都得重新生成一遍才对
            # 生成TF-IDF矩阵
            vectorizer = TfidfVectorizer()
            # 得从数据集里读出一些东西来然后生成这个矩阵。

            # 认为到这里已经手动完成了数据读取了，所以直接用self.text_list
            tfidf_matrix_location = self.test_location + "/tfidf_matrix.pkl"

            if model =="new":
                # 合并所有文本（目标文本+数据集）
                # corpus = text_list + self.text_list
                corpus = text_list + [self.list_to_one(self.text_list)]
                tfidf_matrix = vectorizer.fit_transform(corpus)
                # pickle.dump(tfidf_matrix, open(tfidf_matrix_location, "wb"))
            elif model == "reload":
                tfidf_matrix = pickle.load(open(tfidf_matrix_location, "rb"))
            self.tfidf_matrix = tfidf_matrix
        else:
            # 如果已经生成过TF-IDF矩阵，则直接返回
            tfidf_matrix = self.tfidf_matrix

        return tfidf_matrix
    
    def _calculate_kl_divergence(self, P_dist, Q_dist):
        # 计算KL散度,这个是计算输入文段与已有数据集的的KL散度。
        # 合并词表
        vocab = set(P_dist.keys()).union(Q_dist.keys())     
        # 对齐概率向量
        p_vec  = np.array([P_dist.get(w, 1e-10) for w in vocab])
        q_vec  = np.array([Q_dist.get(w, 1e-10) for w in vocab])   

        kl_divergence = entropy(p_vec, q_vec)

        return kl_divergence
    
    def _calculate_kl_divergence2(self, P_dist, Q_dist):
        laplace_smoothing =1e-9
        # 合并词表（避免遗漏词汇）
        vocabulary = set(P_dist.keys()).union(Q_dist.keys())     
        
        # 计算概率分布（应用拉普拉斯平滑）
        P = {}
        Q = {}
        for word in vocabulary:
            # 目标文本概率
            P[word] = (P_dist.get(word, 1e-10) + laplace_smoothing) / (len(P_dist) + laplace_smoothing * len(vocabulary))
            # 参考语料库概率
            Q[word] = (Q_dist.get(word, 1e-10) + laplace_smoothing) / (len(Q_dist) + laplace_smoothing * len(vocabulary))
        
        # 计算KL散度
        kl_divergence = 0.0
        for word in vocabulary:
            if P[word] > 0 and Q[word] > 0:
                kl_divergence += P[word] * np.log(P[word] / Q[word])
        
        return kl_divergence        
    
    def calculate_kl_divergence(self, text):
        # 计算KL散度,这个是计算输入文段与已有数据集的的KL散度。
        target_dist = self._build_distribution(text) # 先转化成特定的数据类型
        data_str = self.list_to_one(self.text_list)
        data_dist = self._build_distribution(data_str)

        kl_divergence = self._calculate_kl_divergence(target_dist,data_dist)
        # kl_divergence = self._calculate_kl_divergence2(target_dist,data_dist)
        
        # KL值范围	文本特性判断	典型场景
        # 0 ~ 0.3	通用表达	新闻报道、日常对话
        # 0.3 ~ 0.7	中等特异性	科技论文、专业文档
        # 0.7 ~ 1.2	高特异性	医学术语、法律条款
        # >1.2	异常文本	加密信息、生造词文本

        return kl_divergence
    


    def _build_distribution(self,corpus,epsilon=1e-10):
        # 统计词频并添加平滑项避免零概率
        word_counts = Counter(corpus)
        total = sum(word_counts.values()) + epsilon * len(word_counts)
        distribution = {word: (count + epsilon) / total for word, count in word_counts.items()}

        return distribution

        print("unfinished yet")

    def load_THUCNnews_random(self,num = 1145):
        # 从THUCNnews数据集里随机抽取一些数据，用于生成权重
        location = self.data_location

        type_list = os.listdir(location)
        text_list = [] 
        for i in range(num):
            # 先随机一个文件夹

            type_location = random.choice(type_list)

            # 然后再随机一个文件
            file_list = os.listdir(os.path.join(location,type_location))

            file_location = random.choice(file_list)

            # 然后读取这个文件
            text_single = self.load_text(os.path.join(location,type_location,file_location))

            text_list.append(copy.deepcopy(text_single))

            print("load_THUCNnews_random: loading..."+str(i)+"/"+str(num))
        
        # 来个计数的，看看数据集多大
        len_all = 0 
        for text_single in text_list:
            len_all += len(text_single)
        print("load_THUCNnews_random: len_all="+str(len_all))
        
        self.text_list = text_list

        return text_list
    
    def load_SSBooks(self, num = 20):
        # 这个就不应该来随机性了，顶多可以调一下顺序什么的。现在还写不了，回头看看数据集到底长啥样
        self.set_reference_location(model="SSBooks")
        location = self.data_location
        book_list = os.listdir(location)
        text_list = [] 

        for book_single in book_list:
            # 先来个最简单的，全都读取进来。
            text_single = self.load_text(os.path.join(location,book_single))
            
            text_list.append(copy.deepcopy(text_single))

            print("load_SSBooks: loading..." + book_single)
        
        # 看看，直接读能不能好使
        self.text_list = text_list
        return text_list

    
    def load_reference_text(self):
        # text_reference = "当朝大学士，统共有五位"
        # 直接从示例里面拿一个好了。
        text_reference = self.text_list[0]

        # 这个应该更暴力一点，从硬盘里读一个固定的，不然太捞了，相当于reference不一样了。
        # 用SSBooks数据集的话，上下两个是等价的。
        location = 'D:/data/SSBooks'
        # book_single = '21世纪美军作战研究.md'
        book_single = '航天器轨道动力学与控制（上）.md'
        text_single = self.load_text(os.path.join(location,book_single))
        
        # 截取一段长度差不多的吧，不然不是拉了。
        text_reference = text_single[10:100010]
        return text_reference
    
    def list_to_one(self,text_list):
        # 暴力出奇迹，合并成一个算了。
        return ' '.join(text_list)
    
    def set_reference_location(self, model="SSBooks"):
        # model就是那里面的文件夹名称了SSBooks或者THUCNews
        self.data_location = "D:/data/" + model
        print("set_reference_location: data_location="+self.data_location)
        return self.data_location


    
if __name__ == "__main__":
    # 先搞一点在这里试一下看看成色。
    flag = 0
    if flag == 0:
        from text_transfer.demo_prompts import demo_prompt
        demo = demo_prompt()
        calculator = entropy_calculate()
        # calculator.load_THUCNnews_random(1145) # 这个分开写就可以按需加载，赞美自己。
        calculator.load_SSBooks(20)
        
        text_tag = ["官八股","文艺辞藻","术语堆叠","飞机" ,"智能","文科","相加"]
        for text_tag_single in text_tag:
            text = demo.get_text(text_tag_single)
            print(text)
            print("H_Bigram="+str(calculator.calculate_Bigram(text)))
            print("H_Ngram2="+str(calculator.calculate_Ngram(text,n=2)))
            print("H_zi="+str(calculator.calculate_zi_entropy(text)))
            print("bili="+str(calculator.calculate_concentration(text)))
            print("tfidf="+str(calculator.calculate_tfidf_concentration([text])))
            # # print(calculator.calculate_tfidf_concentration([text],model="THUCNnews"))
            print("kl="+str(calculator.calculate_kl_divergence(text)))
    elif flag == 1:
        calculator = entropy_calculate()
        # calculator.load_THUCNnews_random(1145) # 这个分开写就可以按需加载，赞美自己。
        calculator.load_SSBooks(20)# 看看能不能正常加载