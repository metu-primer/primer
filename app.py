from flask import Flask, request, render_template
from system_manager import SystemManager

# Initialize Flask app
app = Flask(__name__)


# Initialize System Manager
system_manager = SystemManager()


@app.route('/')
def intro():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    system_manager.handle_request(request.form['query'], request.form['model'], request.form['flags'])

    return


if __name__ == '__main__':
    app.run(debug=True)
