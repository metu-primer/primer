from flask import Flask, request, jsonify
import logging
from flask_cors import CORS
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)


@app.route('/predict', methods=['POST'])
def predict():

    data = request.get_json()

    query = data.get('query')
    selected_index = data.get('selectedIndex')
    url_list = data.get('url')


    logger.info(f"Query: {query}")
    logger.info(f"Selected Index: {selected_index}")
    logger.info(f"URL List: {url_list}")




    return jsonify({

        "query": query,
        "index method": selected_index,
        "url": url_list[0]

    })

if __name__ == '__main__':
    app.run(debug=True)
