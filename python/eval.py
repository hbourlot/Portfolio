import json
from pathlib import Path
import math
import numpy as np
from sentence_transformers import SentenceTransformer
from numpy.typing import ArrayLike

EMBEDDINGS_PATH = Path(__file__).parent.parent / "src" / "assets" / "embeddings.json"
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"
THRESHOLD = 0.5

TESTS = [
    ("who am i talking to?", "intro"),
    ("quem é esse cara?", "intro"),
    ("how did you end up programming?", "journey"),
    ("como você começou na programação?", "journey"),
    ("what do you like doing on weekends?", "hobbies"),
    ("você faz muay thai?", "hobbies"),
    ("are you in portugal?", "location"),
    ("você mora em lisboa?", "location"),
    ("can you speak english well?", "languages"),
    ("is 42 a real school?", "what-is-42"),
    ("como é a escola 42?", "what-is-42"),
    ("did you go to university?", "education"),
    ("what are you working on these days?", "specialization"),
    ("have you used neural networks?", "machine-learning"),
    ("list your projects", "projects"),
    ("tell me about the chess game", "transcendence"),
    ("did you write a web server?", "webserv"),
    ("você sabe usar containers?", "inception"),
    ("did you recreate bash?", "minishell"),
    ("tell me about the wolfenstein project", "cub3d"),
    ("what do you know about mutexes?", "philosophers"),
    ("which project do you like most?", "favorite-project"),
    ("what was the toughest bug you fixed?", "hardest-problem"),
    ("can you write sql queries?", "data-pipeline"),
    ("what tools do you use?", "skills"),
    ("is this chatbot using gpt?", "this-site"),
    ("are you hiring-ready?", "open-to-work"),
    ("você está procurando vaga?", "open-to-work"),
    ("what did you do before 42?", "experience"),
    ("do you work well with others?", "teamwork"),
    ("what's your weak point?", "strengths-weaknesses"),
    ("would you work from home?", "work-model"),
    ("why are you the right candidate?", "why-hire"),
    ("what's your linkedin?", "contact"),
    ("qual é seu email?", "contact"),
    # off-topic
    ("what's the weather today?", None),
    ("how do I bake a chocolate cake?", None),
    ("who won the world cup in 2022?", None),
    ("what is the capital of australia?", None),
    ("recommend me a movie", None),
    ("how much is bitcoin worth?", None),
    ("qual é a melhor praia do brasil?", None),
    ("translate hello to japanese", None),
    ("what's 17 times 23?", None),
    ("como faço arroz?", None),
]


def normalize(vectors: list[list[float]]) -> list[list[float]]:

    result = []

    for v in vectors:
        norm = math.sqrt(sum(x * x for x in v))
        if norm == 0:
            result.append([0.0] * len(v))
        else:
            result.append([x / norm for x in v])

    return result


def dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def all_scores(
    queries: list[list[float]], vectors: list[list[float]]
) -> list[list[float]]:
    """Calculate similarity scores between every query and embedding vector.

    Args:
        queries: Iterable of query embedding vectors.
        vectors: Iterable of reference embedding vectors.

    Returns:
        A matrix where each row contains the dot-product scores between one
        query and all reference vectors, in the same order as ``vectors``.
    """

    scores = []
    for q in queries:
        row = []
        for v in vectors:
            row.append(dot(a=q, b=v))
        scores.append(row)
    return scores


def best_match(row: list[float]) -> int:
    """Return the index with the highest similarity score."""

    if not row:
        raise ValueError("cannot find a match in an empty score list")

    best_i = 0
    for index in range(1, len(row)):
        if row[index] > row[best_i]:
            best_i = index
    return best_i


if __name__ == "__main__":

    # All content from embedding path/file
    index = json.loads(s=EMBEDDINGS_PATH.read_text())

    # All 'id' from embedding file
    ids: list[str] = [row["id"] for row in index]

    # All 'embedding' row from embedding file
    vectors: list[list[float]] = normalize([row["embedding"] for row in index])

    # Initializing transformer model
    model = SentenceTransformer(MODEL_NAME)

    # Encodding all my QUESTIONS to test
    queries: list[list[float]] = normalize(
        [[float(f) for f in item] for item in model.encode([q for q, _ in TESTS])]
    )

    # Creating array of dot product of queries|QUESTIONS to test| and vectors|Embedding row of embedding file|
    scores: list[list[float]] = all_scores(queries, vectors)

    top_ids: list = []
    top_scores: list = []
    for row in scores:
        i: float = best_match(row)
        top_ids.append(ids[int(i)])
        top_scores.append(row[int(i)])

    def predict(threshold: float) -> list[int | None]:
        return [
            ids if scores >= threshold else None
            for ids, scores in zip(top_ids, top_scores)
        ]

    for (question, expected), got, s in zip(TESTS, predict(THRESHOLD), top_scores):
        mark = "OK" if got == expected else "FAIL"
        print(f"{mark} {s:.2f} {question!r:45} expected={expected} got={got}")
