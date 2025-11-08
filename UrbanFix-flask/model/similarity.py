from transformers import AutoTokenizer, AutoModel
import torch
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained("sentence-transformers/paraphrase-MiniLM-L6-v2")
model = AutoModel.from_pretrained("sentence-transformers/paraphrase-MiniLM-L6-v2")

# Function to get embeddings for a sentence or paragraph
def get_embedding(text):
    # Tokenize and encode the text
    inputs = tokenizer(text, return_tensors="pt", max_length=512, truncation=True, padding=True)
    # Get the embeddings (we use the last hidden state)
    with torch.no_grad():
        outputs = model(**inputs)
    # Take the mean of all token embeddings to get a single vector (sentence-level embedding)
    embeddings = outputs.last_hidden_state.mean(dim=1).squeeze().cpu().numpy()
    return embeddings

# Function to compute similarity between two pieces of text
def compute_similarity(text1, text2):
    # Get embeddings for both texts
    embedding1 = get_embedding(text1)
    embedding2 = get_embedding(text2)

    # Compute cosine similarity between the embeddings
    similarity = cosine_similarity([embedding1], [embedding2])
    return similarity[0][0]

def department(category, pred_cat, description):
    threshold = 0.15
    departments = {
        "garbage":"Department of Solid Waste Management",           
        "footpath":"Public Works Department (PWD)",
        "manholes":"Drainage or Sewerage Department",
        "potholes":"Public Works Department (PWD)",
        "street sign":"Public Works Department (PWD)",
        "wires":"Electrical Department",
        "streetlight":"Electrical Department",
        "sewage":"Drainage Department"
    }

    # Finding Similarity between user input category and description
    cat_desc = compute_similarity(category, description)

    # Finding Similarity between every predicted category and description
    pred_cat_desc_list =  list(map(lambda x: compute_similarity(x, description), pred_cat))

    # sorting all of predicted category which passes threshold value.
    pred_passed = []
    for i in pred_cat_desc_list:
        if i >= threshold:
            # Appended value pair -> (similarity value, index with respect to original predicted list)
            pred_passed.append([i, pred_cat_desc_list.index(i)])

    # Dictionary for final result
    result_dict = dict()
    # Checking if user input category should go in result
    if cat_desc >= threshold:
        result_dict.setdefault(category, departments.get(category))

    # Checking and adding the predicted categories which cross threshold
    for i in pred_passed:
        if i[0] >= threshold:
            result_dict.setdefault(pred_cat[i[1]], departments.get(pred_cat[i[1]]))
    return result_dict

if __name__ == '__main__':
    category = input('Input from user:')
    predicted_category = [i for i in input('The predicted categories:').rstrip().split() ]
    description = input("Enter the description:")

    val = department(category=category, pred_cat=predicted_category, description=description)
    print(val)