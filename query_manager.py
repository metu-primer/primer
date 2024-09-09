class QueryManager:
    def process_query(self, model, preprocess, query_text, config):
        # Tokenize the input query text
        text = preprocess.tokenize([query_text]).to(model.device)


        # Return the prediction result
        return {"message": "Query processed", "text": query_text}