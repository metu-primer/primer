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
    global selected_device
    global threshold

    data = request.get_json()

    query = data.get('query')
    selected_index = data.get('selectedIndex')
    url_list = data.get('url')
    k = data.get('k')
    selected_device = data.get('selectedDevice')
    threshold = data.get('threshold')


    logger.info(f"Query: {query}")
    logger.info(f"Selected Index: {selected_index}")
    logger.info(f"URL List: {url_list}")
    logger.info(f"k: {k}")
    logger.info(f"Selected Device: {selected_device}")
    logger.info(f"Threshold: {threshold}")

    url_list = url_list[0]

    def clean_path(path):
        return path.replace("\\\\", "\\")
    
    url_list = clean_path(url_list)



    images, suggestion = system_manager( query, selected_index, url_list, k, selected_device, threshold)


    # Convert the dictionary to a list of dictionaries for the response
    image_list = [{"name": name, "data": data} for name, data in images.items()]
    
    return jsonify({
        "images": image_list,
        "index method": selected_index,
        "url": url_list[0],
        "query": suggestion,
        "k": k,
        "selected_device": selected_device,
        "threshold": threshold,
    })
    
if __name__ == '__main__':
    app.run(debug=True)

