import clip
import torch
import re


class QueryManager:

    def __init__(self, model, processor):
        self.device = model.device if hasattr(model, 'device') else "cuda" if torch.cuda.is_available() else "cpu"
        self.model, self.preprocess = model, processor

    def clean_text(self, text):
        text = text.lower()
        text = re.sub(r"[-()\"#/@;:<>{}+=~|.?,!,...$§]", "", text)
        return text

    def process_query(self,query):
        query = self.clean_text(query)
        # Not sure about tokenize method
        query = clip.tokenize([query]).to(self.device)
        query = self.model.encode_text(query)
        return query

    def handle_result(self, query, model, features, flags):
        # TODO: handle the result and return better version
        result = None
        return result
