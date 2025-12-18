from flask import Flask,request
app = Flask(__name__)

@app.route('/')
def normalgreetings():
    return "Go to reddy greetings"

@app.route('/reddygreetings',methods=["GET","POST"])
def reddysays():
    data = request.get_json()
    name = data.get('name')
    return f'Hello world im reddy server {name}'

if __name__ == "__main__":
    app.run(debug=True,port=4483)

