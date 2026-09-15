from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def rank_papers(query,papers):
    texts=[
        paper["title"]+paper["abstract"]
        for paper in papers
    ]
    document=query+texts

    vectorizer=TfidfVectorizer(stop_words="english")
    tfidf_matrix=vectorizer.fit_transform(document)

    similarity_scores=cosine_similarity(
        tfidf_matrix[0:1],
        tfidf_matrix[1:]
    )[0]

    for paper,score in zip(papers,similarity_scores):
        paper["relevance_score"]=round(float(score),4)

    paper.sort(
        key=lambda paper : paper["relevance_score"],
        reverse=True
    )    

    return papers