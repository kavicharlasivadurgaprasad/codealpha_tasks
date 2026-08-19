import json
import random

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Load chatbot data
with open("data/intents.json", "r") as file:
    data = json.load(file)


# Store patterns and corresponding responses
patterns = []
responses = []


for intent in data["intents"]:

    for pattern in intent["patterns"]:

        patterns.append(pattern)

        responses.append(intent["responses"])


# Create TF-IDF vectorizer
vectorizer = TfidfVectorizer()

pattern_vectors = vectorizer.fit_transform(patterns)


def get_response(user_input):

    # Convert user's question into TF-IDF vector
    user_vector = vectorizer.transform([user_input])

    # Calculate similarity
    similarities = cosine_similarity(
        user_vector,
        pattern_vectors
    )

    # Find the highest similarity
    best_match_index = similarities.argmax()

    best_score = similarities[0][best_match_index]
    print("User:", user_input)
    print("Best match:", patterns[best_match_index])
    print("Similarity:", best_score)


    # Minimum similarity threshold
    if best_score < 0.5:

        return (
            "Sorry, I don't understand your question. "
            "Could you please rephrase it?"
        )


    # Return the corresponding response
    return random.choice(
        responses[best_match_index]
    )
