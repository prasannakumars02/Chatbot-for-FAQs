from pathlib import Path
import sqlite3
from utils.nlp import FAQMatcher, preprocess_text

# connect to DB
base = Path(__file__).resolve().parent.parent
db_path = base / "database" / "chatbot.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
rows = conn.execute('SELECT faq_id, question, answer FROM FAQs').fetchall()
print('FAQ count:', len(rows))
for r in rows:
    print(r['faq_id'], r['question'])

faqs = [dict(r) for r in rows]
matcher = FAQMatcher()
matcher.build(faqs)
q = 'How do I login?'
res = matcher.best_match(q)
print('\nTest query:', q)
print('Cleaned:', preprocess_text(q))
print('Matched:', res.matched)
print('Confidence:', res.confidence)
print('Question:', res.question)
print('Answer:', res.answer)

# Show top scores
from sklearn.metrics.pairwise import cosine_similarity
if matcher._matrix is not None:
    vec = matcher._vectorizer.transform([preprocess_text(q)])
    scores = cosine_similarity(vec, matcher._matrix).flatten()
    ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)
    print('\nTop scores:')
    for idx, sc in ranked[:5]:
        print(idx, sc, faqs[idx]['question'])
