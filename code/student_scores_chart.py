import argparse
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import requests

URL = "https://jsonplaceholder.typicode.com/users"

# sample data, used only if the API gives nothing usable
SAMPLE = [
    {"name": "Aarav", "score": 82}, {"name": "Diya", "score": 91},
    {"name": "Kabir", "score": 67}, {"name": "Meera", "score": 88},
    {"name": "Rohan", "score": 74}, {"name": "Sana", "score": 95},
    {"name": "Vihaan", "score": 59}, {"name": "Isha", "score": 79},
    {"name": "Arjun", "score": 85}, {"name": "Priya", "score": 72},
]


def clean(rows):
    students = []
    for row in rows if isinstance(rows, list) else []:
        if not isinstance(row, dict):
            continue
        name = row.get("name") or row.get("student")
        try:
            score = float(row.get("score", row.get("test_score")))
        except (TypeError, ValueError):
            continue
        # scores are out of 100, anything else is bad data
        if name and 0 <= score <= 100:
            students.append({"name": str(name), "score": score})
    return students


def get_scores(url):
    try:
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        data = r.json()
    except (requests.RequestException, ValueError) as e:
        print(f"API fetch failed ({e}), using sample data.")
        return []
    if isinstance(data, dict):
        for key in ("students", "data", "results"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
    return clean(data)


def draw_chart(students, average, out):
    names = [s["name"] for s in students]
    scores = [s["score"] for s in students]
    colours = ["#2e7d6b" if s >= average else "#c0564b" for s in scores]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    bars = ax.bar(names, scores, color=colours, edgecolor="white")
    ax.axhline(average, color="#1f3a5f", linestyle="--", linewidth=1.4,
               label=f"Class average = {average:.1f}")
    for bar, score in zip(bars, scores):
        ax.text(bar.get_x() + bar.get_width() / 2, score + 1.2,
                f"{score:g}", ha="center", fontsize=9)
    ax.set_ylim(0, 108)
    ax.set_ylabel("Test score (out of 100)")
    ax.set_xlabel("Student")
    ax.set_title("Student test scores vs class average")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url", default=URL)
    p.add_argument("--sample", action="store_true")
    p.add_argument("--out", default="student_scores.png")
    args = p.parse_args()

    students = [] if args.sample else get_scores(args.url)
    source = "API"
    if not students:
        students, source = SAMPLE, "SAMPLE (fallback)"

    scores = [s["score"] for s in students]
    average = statistics.fmean(scores)
    print(f"Source: {source} | Students: {len(scores)}")
    print(f"Average score: {average:.2f} | Median: {statistics.median(scores):.1f} | "
          f"Highest: {max(scores):g} | Lowest: {min(scores):g}")
    draw_chart(students, average, args.out)
    print(f"Bar chart saved to {args.out}")


if __name__ == "__main__":
    main()
