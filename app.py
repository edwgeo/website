from flask import Flask, render_template, jsonify
app = Flask(__name__)

@app.route("/")
def index():
	return render_template("index.html")

@app.route("/resume")
def resume():
	return jsonify({
        	"name": "Edwin George",
        	"title": "Software Engineer",
        	"skills": ["Python", "PostgreSQL", "React", "AWS"],
        	"experience": [
            	{"company": "ServiceNow", "role": "Software Engineer"},
            	{"company": "Neoboard", "role": "Intern"},
        	],
    	})

if __name__ == "__main__":
	app.run(host="0.0.0.0", port=80)
