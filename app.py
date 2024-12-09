<<<<<<< HEAD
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
=======
from flask import Flask, request, jsonify
import logging
from system_manager import system_manager 
from flask_cors import CORS
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)


@app.route('/predict', methods=['POST'])
def predict():
    global query
    global selected_index
    global url_list

    data = request.get_json()

    query = data.get('query')
    selected_index = data.get('selectedIndex')
    url_list = data.get('url')
    k = data.get('k')


    logger.info(f"Query: {query}")
    logger.info(f"Selected Index: {selected_index}")
    logger.info(f"URL List: {url_list}")
    logger.info(f"k: {k}")

    url_list = url_list[0]

    def clean_path(path):
        return path.replace("\\\\", "\\")
    
    url_list = clean_path(url_list)



    images = system_manager( query, selected_index, url_list, k)


    return jsonify({

        "images": images,
        "index method": selected_index,
        "url": url_list[0],
        "query": query,
        "k": k

    })

if __name__ == '__main__':
    app.run(debug=True)
>>>>>>> fb3c632e5ee9168171e7363ada7b83530500eaa2
