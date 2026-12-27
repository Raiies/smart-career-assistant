"""Skill catalogue: name -> (category, aliases, learning resource URL, practice project)."""
import re

SKILLS = {
    "Python": ("Programming", ["python"], "https://docs.python.org/3/tutorial/", "Build a command-line tool that cleans and summarises a CSV file."),
    "Java": ("Programming", ["java"], "https://dev.java/learn/", "Build a library management system with unit tests."),
    "JavaScript": ("Programming", ["javascript"], "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", "Build an interactive to-do app."),
    "TypeScript": ("Programming", ["typescript"], "https://www.typescriptlang.org/docs/", "Convert a small JavaScript app to TypeScript."),
    "C++": ("Programming", ["c++"], "https://www.learncpp.com/", "Write a simple particle simulation."),
    "C#": ("Programming", ["c#"], "https://learn.microsoft.com/dotnet/csharp/", "Build a desktop expense tracker."),
    "Dart": ("Programming", ["dart"], "https://dart.dev/guides", "Write a console quiz game."),
    "SQL": ("Data", ["sql", "mysql", "postgresql", "sqlite"], "https://sqlbolt.com/", "Design a store database and write ten reporting queries."),
    "Pandas": ("Data", ["pandas"], "https://pandas.pydata.org/docs/getting_started/", "Analyse a public dataset and report findings."),
    "NumPy": ("Data", ["numpy"], "https://numpy.org/learn/", "Implement linear regression from scratch."),
    "Data Visualization": ("Data", ["data visualization", "data visualisation", "plotly", "matplotlib", "seaborn"], "https://plotly.com/python/", "Create an interactive dashboard from public data."),
    "Excel": ("Data", ["excel"], "https://support.microsoft.com/excel", "Build a budget workbook with pivot tables."),
    "Power BI": ("Data", ["power bi", "powerbi"], "https://learn.microsoft.com/power-bi/", "Build a sales report with filters."),
    "Statistics": ("Data", ["statistics", "statistical analysis"], "https://www.khanacademy.org/math/statistics-probability", "Run and explain an A/B test analysis."),
    "Machine Learning": ("AI", ["machine learning", "predictive modeling"], "https://developers.google.com/machine-learning/crash-course", "Train and evaluate a price prediction model."),
    "Deep Learning": ("AI", ["deep learning", "neural networks", "neural network"], "https://www.deeplearning.ai/", "Train an image classifier."),
    "Reinforcement Learning": ("AI", ["reinforcement learning", "marl", "mappo", "ppo"], "https://spinningup.openai.com/", "Train an agent on a Gymnasium environment."),
    "NLP": ("AI", ["nlp", "natural language processing", "text mining"], "https://huggingface.co/learn/nlp-course", "Build a text classifier for reviews."),
    "Computer Vision": ("AI", ["computer vision", "opencv", "image processing"], "https://docs.opencv.org/4.x/d9/df8/tutorial_root.html", "Build an object counter for video."),
    "PyTorch": ("AI", ["pytorch"], "https://pytorch.org/tutorials/", "Rebuild a neural network with a custom training loop."),
    "TensorFlow": ("AI", ["tensorflow", "keras"], "https://www.tensorflow.org/tutorials", "Deploy a small Keras model."),
    "Scikit-learn": ("AI", ["scikit-learn", "sklearn", "scikit learn"], "https://scikit-learn.org/stable/tutorial/", "Compare models using cross-validation."),
    "FastAPI": ("Web", ["fastapi"], "https://fastapi.tiangolo.com/tutorial/", "Serve a model behind a documented REST API."),
    "REST APIs": ("Web", ["rest api", "rest apis", "restful"], "https://restfulapi.net/", "Design a CRUD API for a blog."),
    "HTML": ("Web", ["html", "html5"], "https://developer.mozilla.org/en-US/docs/Learn", "Build a personal portfolio page."),
    "CSS": ("Web", ["css", "css3"], "https://developer.mozilla.org/en-US/docs/Web/CSS", "Make a portfolio page responsive."),
    "React": ("Web", ["react", "react.js", "reactjs"], "https://react.dev/learn", "Build a job board front end."),
    "Node.js": ("Web", ["node.js", "nodejs"], "https://nodejs.org/en/learn", "Build an authenticated API."),
    "Django": ("Web", ["django"], "https://docs.djangoproject.com/", "Build a blog with user accounts."),
    "Flutter": ("Mobile", ["flutter"], "https://docs.flutter.dev/", "Build a notes app with local storage."),
    "Firebase": ("Mobile", ["firebase"], "https://firebase.google.com/docs", "Add sign-in and cloud storage to an app."),
    "Git": ("Tools", ["git", "github", "gitlab"], "https://git-scm.com/book", "Publish a project with branches and pull requests."),
    "Docker": ("Tools", ["docker"], "https://docs.docker.com/get-started/", "Containerise a web app and its database."),
    "Linux": ("Tools", ["linux"], "https://linuxjourney.com/", "Deploy an app on a Linux machine."),
    "AWS": ("Tools", ["aws", "amazon web services"], "https://aws.amazon.com/training/", "Host a static site and an API."),
    "Testing": ("Tools", ["pytest", "unit testing", "software testing", "junit"], "https://docs.pytest.org/", "Add tests to an existing project."),
    "Communication": ("Soft", ["communication"], "https://www.coursera.org/search?query=communication%20skills", "Present one of your projects in five minutes."),
    "Teamwork": ("Soft", ["teamwork", "collaboration", "team player"], "https://www.coursera.org/search?query=teamwork", "Contribute to a group or open-source project."),
    "Problem Solving": ("Soft", ["problem solving", "problem-solving"], "https://www.coursera.org/search?query=problem%20solving", "Write up how you solved a difficult bug."),
    "Leadership": ("Soft", ["leadership", "team lead"], "https://www.coursera.org/search?query=leadership", "Lead a small student project."),
}

_PATTERNS = {
    name: re.compile("|".join(rf"(?<![\w+#]){re.escape(a)}(?![\w+#])" for a in aliases), re.I)
    for name, (_, aliases, _, _) in SKILLS.items()
}


def extract_skills(text: str) -> list[str]:
    return [name for name, pattern in _PATTERNS.items() if pattern.search(text or "")]
